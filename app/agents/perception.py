import re
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.settings import settings
from app.models.state import AgentState
from app.services import knowledge_base, perception_cache
from app.services.llm import LLMDailyQuotaExhausted, invoke_with_retry
from app.services.geocoding_service import HCMC_STREET_GAZETTEER, geocode_street, name_in_text


class PerceptionError(RuntimeError):
    """Raised in strict mode when the LLM extraction cannot be used."""


# class schemas về thông tin của các địa điểm ngập lụt được Gemini tổng hợp từ internet
class FloodHazardEntity(BaseModel):
    street: str = Field(
        description="Tên tuyến đường bị ngập lụt tại TP.HCM (ví dụ: 'Trần Xuân Soạn', 'Quốc Hương')"
    )
    ward: Optional[str] = Field(
        default=None,
        description="Phường hoặc Xã nơi xảy ra ngập (ví dụ: 'Thảo Điền', 'Linh Đông', 'Hiệp Bình Chánh')",
    )
    district: Optional[str] = Field(
        default=None,
        description="Quận, Huyện hoặc Thành phố trực thuộc (ví dụ: 'Quận 7', 'Gò Vấp', 'TP Thủ Đức', 'Nhà Bè')",
    )
    location_description: Optional[str] = Field(
        default=None,
        description="Đoạn đường hoặc giao lộ cụ thể bị ngập (ví dụ: 'ngã tư Nguyễn Văn Khối - Lê Văn Thọ', 'trước chợ Thủ Đức')",
    )
    depth_cm: Optional[float] = Field(
        default=None, description="Độ sâu ngập ước tính theo cm (nếu có)"
    )
    time_window: Optional[str] = Field(
        default=None,
        description="Khung giờ hoặc thời điểm xảy ra ngập (ví dụ: '17h30', 'chiều 19/10', 'giờ tan tầm')",
    )
    severity: Optional[str] = Field(
        default="ngập",
        description="Mức độ ngập (ví dụ: 'ngập sâu', 'ngập nửa bánh xe', 'ngập nhẹ')",
    )
    reason: Optional[str] = Field(
        default=None,
        description="Nguyên nhân gây ngập (ví dụ: 'triều cường', 'mưa lớn kéo dài')",
    )


# Class data schemas để Gemini trả về các thông tin theo yêu cầu từ propmt
# trong đó:
# - hazards là danh sách các địa điểm ngập lụt
# - FloodHazardEntity là class schema về thông tin của các địa điểm ngập lụt (được định nghĩa ở trên)
class FloodNewsExtraction(BaseModel):
    hazards: List[FloodHazardEntity] = Field(
        default_factory=list,
        description="Danh sách các điểm/tuyến đường bị ngập trích xuất được từ bản tin",
    )


def traffic_perception_agent(state: AgentState) -> AgentState:
    """
    Traffic Perception Agent (Master/Perception Agent):
    Uses Gemini LLM (settings.GEMINI_MODEL) with structured entity extraction to parse unstructured
    Vietnamese news text, extract flood hazards (street, ward, district, depth, time), and geocode them into spatial avoid_points.
    """
    logs = state.get("logs", [])
    logs.append("[1. Perception Agent] Parsing news_context with Gemini Flash...")

    news_text = state["news_context"]
    strict = state.get("strict_perception", False)
    detected_hazards: List[Dict[str, Any]] = []
    llm_succeeded = False
    state["perception_source"] = "none"

    if not news_text.strip():
        state["perceived_hazards"] = []
        state["avoid_points"] = []
        logs.append("  [!] Warning: Empty news_context, nothing to extract.")
        return state

    # RQ3: knowledge base first. A hit needs every street of the news to have a live, approved entry; then
    # no LLM call is made. Off by default (settings.KB_ENABLED), so the frozen RQ1 behaviour is unchanged.
    if settings.KB_ENABLED:
        kb_result = knowledge_base.try_lookup(news_text)
        if kb_result.hit:
            state["perceived_hazards"] = kb_result.hazards
            state["avoid_points"] = kb_result.hazards
            state["perception_source"] = "kb"
            logs.append(f"  -> [Knowledge Base] hit: {len(kb_result.hazards)} live approved hazards, no LLM call.")
            return state

    if strict and not settings.GOOGLE_API_KEY:
        raise PerceptionError("strict perception requires GOOGLE_API_KEY / GEMINI_API_KEY")

    # 1. Attempt LLM Structured Extraction via Gemini Flash
    if settings.GOOGLE_API_KEY:
        try:
            model = ChatGoogleGenerativeAI(
                model=settings.GEMINI_MODEL,
                temperature=0.0,
                google_api_key=settings.GOOGLE_API_KEY,
                max_retries=2,
            )
            structured_extractor = model.with_structured_output(FloodNewsExtraction)
            prompt = (
                "Bạn là Tác tử Cảm nhận Giao thông (Traffic Perception Agent) trong Hệ thống Định tuyến Đa tác tử TP.HCM (Thành phố Hồ Chí Minh - Việt Nam).\n"
                "Hãy đọc bản tin/thông tin giao thông ngập lụt sau đây (từ VnExpress, Tuổi Trẻ, mạng xã hội...) và trích xuất danh sách tất cả các điểm ngập lụt với các thuộc tính cụ thể:\n"
                "- street: Tên đầy đủ của tuyến đường bị ngập (ví dụ: 'Trần Xuân Soạn', 'Quốc Hương', 'Nguyễn Văn Khối'). Không viết tắt.\n"
                "- ward: Tên phường hoặc xã nơi con đường tọa lạc nếu bài viết có nêu (ví dụ: 'Thảo Điền', 'Linh Đông', 'Hiệp Bình Chánh').\n"
                "- district: Tên quận, huyện hoặc TP trực thuộc nếu bài viết có nêu (ví dụ: 'Quận 7', 'Gò Vấp', 'TP Thủ Đức', 'Nhà Bè').\n"
                "- location_description: Đoạn đường hoặc giao lộ cụ thể bị ngập nếu có (ví dụ: 'ngã tư Lê Văn Thọ', 'đoạn chân cầu', 'trước cổng chợ').\n"
                "- depth_cm: Độ sâu ngập ước tính theo cm dưới dạng số (ví dụ: 'ngập 40cm' -> 40, 'nửa mét' -> 50; nếu không có số đo thì để null).\n"
                "- time_window: Khung giờ, buổi hoặc ngày xảy ra ngập (ví dụ: '17h30', 'chiều 19/10', 'giờ cao điểm tan tầm').\n"
                "- severity: Mức độ ngập ('ngập sâu', 'ngập nửa bánh xe', 'ngập nhẹ', 'tê liệt').\n"
                "- reason: Nguyên nhân ngập nếu có ('triều cường dâng cao', 'mưa lớn kéo dài').\n\n"
                "Lưu ý: Chỉ trích xuất thông tin có thực trong văn bản, không tự bịa thêm tên đường hay số đo.\n\n"
                f"--- BẢN TIN NGẬP LỤT ---\n{news_text}\n------------------------\n"
            )
            extraction_result: Optional[FloodNewsExtraction] = None
            if settings.PERCEPTION_CACHE_ENABLED:
                cached = perception_cache.load(settings.GEMINI_MODEL, prompt)
                if cached is not None:
                    try:
                        extraction_result = FloodNewsExtraction.model_validate(cached)
                        logs.append("  [cache] Reused the stored Gemini extraction for this news text.")
                    except Exception:  # an entry that no longer fits the schema is a miss
                        extraction_result = None
                        perception_cache.count_unusable_hit()
            if extraction_result is None:
                extraction_result = invoke_with_retry(structured_extractor.invoke, prompt)
                if settings.PERCEPTION_CACHE_ENABLED:
                    perception_cache.store(settings.GEMINI_MODEL, prompt, extraction_result.model_dump())

            for item in extraction_result.hazards:
                geo_info = geocode_street(item.street, ward=item.ward, district=item.district)
                if geo_info is None:
                    logs.append(f"  -> [Geocoding] Could not locate '{item.street}' reliably; hazard skipped.")
                if geo_info and not any(
                    h["street"].lower() == geo_info["street"].lower()
                    for h in detected_hazards
                ):
                    geo_info["ward"] = item.ward
                    geo_info["district"] = item.district
                    geo_info["location_description"] = item.location_description
                    geo_info["depth_cm"] = item.depth_cm
                    geo_info["time_window"] = item.time_window
                    geo_info["severity"] = item.severity
                    geo_info["reason"] = item.reason
                    detected_hazards.append(geo_info)
                    logs.append(
                        f"  -> [Gemini NLP] Extracted Hazard: '{geo_info['street']}' "
                        f"(Phường: {item.ward or '-'}, Quận: {item.district or '-'}) at "
                        f"({geo_info['lat']}, {geo_info['lon']}), radius={geo_info['radius_m']}m "
                        f"(depth={item.depth_cm}cm, time={item.time_window}, severity={item.severity}, reason={item.reason or '-'})"
                    )
            llm_succeeded = True
            state["perception_source"] = "gemini"
        except LLMDailyQuotaExhausted:
            raise  # never mask a spent daily quota as a gazetteer result
        except Exception as e:
            if strict:
                raise PerceptionError(f"Gemini extraction failed in strict mode: {e}") from e
            logs.append(
                f"  [!] Gemini LLM extraction error: {e}. Falling back to HCMC gazetteer matching..."
            )

    # 2. Gazetteer / Rule-based Fallback if LLM failed or is not available
    if not llm_succeeded and not detected_hazards:
        state["perception_source"] = "gazetteer_fallback"
        for street_key in HCMC_STREET_GAZETTEER.keys():
            if name_in_text(street_key, news_text):
                geo_info = geocode_street(street_key)
                if geo_info and not any(
                    h["street"].lower() == geo_info["street"].lower()
                    for h in detected_hazards
                ):
                    detected_hazards.append(geo_info)
                    logs.append(
                        f"  -> [Gazetteer Fallback] Extracted Hazard: '{geo_info['street']}' at ({geo_info['lat']}, {geo_info['lon']})"
                    )

    state["perceived_hazards"] = detected_hazards
    state["avoid_points"] = detected_hazards

    if detected_hazards:
        logs.append(
            f"  [✓] Perception Complete ({state['perception_source']}): "
            f"{len(detected_hazards)} hazard zones mapped to avoid_points."
        )
    else:
        logs.append("  [!] Warning: No specific street hazard extracted from context.")

    return state
