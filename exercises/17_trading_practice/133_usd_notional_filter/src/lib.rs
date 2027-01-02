//! Exercise 133 - 거래대금 USD 환산과 선물 notional
//!
//! 학습 목표
//! quote 자산의 USD 가치를 찾고, Binance 선물 ticker에서 USD notional 거래대금을 계산한다.
//!
//! 요구사항
//! 1. quote_usd_rate는 quote_asset을 대문자로 바꾸고 스테이블 목록(USDT, USDC, FDUSD, USD1, USDP, TUSD, BUSD, DAI, USDE, USDS, RLUSD, USD)이면 Some(1.0)을 반환하시오.
//! 2. 직접 페어(QUOTE+USDT/USDC/USD/FDUSD) 중 양의 유한한 가격이 있으면 그 값을 반환하시오. 없으면 역방향(USDT+QUOTE, USDC+QUOTE) 가격 p에 대해 1.0/p을 반환하시오.
//! 3. 그래도 없으면 base ∈ [BTC, ETH, BNB, SOL, XRP]에 대해 price_usd[baseUSDT]와 price_usd[baseQUOTE]가 모두 양의 유한값이면 base_usd / quote_per_base를 반환하시오(USDS는 base_usd=1.0). 없으면 None.
//! 4. futures_notional_volume_usd는 quote_volume이 유효한 0 이상 유한 수면 그대로 반환하시오.
//! 5. quote_volume이 없으면 base_volume과 (weighted_avg_price 또는 last_price)가 모두 유효할 때 곱을 반환하고, 없으면 None을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 가격·거래량에 음수, NaN, 무한대가 있으면 유효하지 않은 값으로 취급하시오.

use std::collections::HashMap;

pub fn quote_usd_rate(quote_asset: &str, price_usd: &HashMap<String, f64>) -> Option<f64> {
    todo!()
}

pub fn futures_notional_volume_usd(
    quote_volume: Option<&str>,
    base_volume: Option<&str>,
    weighted_avg_price: Option<&str>,
    last_price: Option<&str>,
) -> Option<f64> {
    todo!()
}

// ---- 아래는 문제 풀이를 돕기 위해 미리 채워 둔 보조 코드입니다 ----
const STABLE_QUOTE_ASSETS: &[&str] = &[
    "USDT", "USDC", "FDUSD", "USD1", "USDP", "TUSD", "BUSD", "DAI", "USDE", "USDS", "RLUSD", "USD",
];
