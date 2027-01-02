//! Exercise 126 - KRX KST 시각·세션·저장 경로
//!
//! 학습 목표
//! KST ISO 시각을 UTC epoch ms로 파싱하고, KST 날짜·요일·세션과 UTC 저장 경로를 quant-floor 규칙대로 계산한다.
//!
//! 요구사항
//! 1. parse_kst_iso_ms는 `YYYY-MM-DDTHH:MM:SS[.fff]+09:00` 형식만 받아 UTC epoch ms를 반환하시오. 형식 오류·월/일/시/분/초 범위 오류·+09:00이 아닌 접미사는 None이어야 하시오.
//! 2. kst_date(ts_ms)는 KST 기준 `YYYY-MM-DD`를 반환하시오. kst_weekday는 KST 기준 0=월요일..6=일요일, kst_is_weekend는 토·일이면 true이시오.
//! 3. kst_session(bucket_start_ms)는 KST 하루 중 시각 기준으로 09:00 전은 "pre", 09:00 이상 15:30 미만은 "regular", 15:30 이상은 "after"를 반환하시오.
//! 4. align_hour(ts_ms)는 UTC epoch 기준 1시간 경계로 내림하시오(음수도 div_euclid 사용).
//! 5. relative_key_5m(hour_start_ms)는 `derived/exchange=krx/market_type=spot/data_type=bar/interval=5m/date=YYYY-MM-DD/hour=HH/bars.parquet`를 UTC 날짜·시각으로 만드시오.
//!
//! 제약 조건
//! - 제공된 days_from_civil/utc_parts 헬퍼를 활용해도 되고 직접 구현해도 된다.
//! - KST 변환을 저장 시각 자체에 적용하지 말고 표시·세션 판정에만 쓰시오.

pub const KST_OFFSET_MS: i64 = 9 * 3_600_000;
pub const HOUR_MS: i64 = 3_600_000;

fn days_from_civil(y: i64, m: i64, d: i64) -> i64 {
    let y = y - i64::from(m <= 2);
    let era = y.div_euclid(400);
    let yoe = y - era * 400;
    let mp = (m + 9).rem_euclid(12);
    let doy = (153 * mp + 2) / 5 + d - 1;
    let doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    era * 146_097 + doe - 719_468
}

fn utc_parts(secs: i64) -> (i64, i64, i64, i64) {
    let days = secs.div_euclid(86_400);
    let hour = secs.rem_euclid(86_400) / 3_600;
    let z = days + 719_468;
    let era = if z >= 0 { z } else { z - 146_096 } / 146_097;
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let y = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let day = doy - (153 * mp + 2) / 5 + 1;
    let month = mp + if mp < 10 { 3 } else { -9 };
    let year = y + if month <= 2 { 1 } else { 0 };
    (year, month, day, hour)
}

pub fn parse_kst_iso_ms(ts: &str) -> Option<i64> {
    todo!()
}

pub fn kst_date(ts_ms: i64) -> String {
    todo!()
}

pub fn kst_weekday(ts_ms: i64) -> i64 {
    todo!()
}

pub fn kst_is_weekend(ts_ms: i64) -> bool {
    todo!()
}

pub fn kst_session(bucket_start_ms: i64) -> &'static str {
    todo!()
}

pub fn align_hour(ts_ms: i64) -> i64 {
    todo!()
}

pub fn relative_key_5m(hour_start_ms: i64) -> String {
    todo!()
}
