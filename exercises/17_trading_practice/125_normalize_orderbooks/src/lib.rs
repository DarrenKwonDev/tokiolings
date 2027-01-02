//! Exercise 125 - 거래소 호가 메시지 정규화
//!
//! 학습 목표
//! 빗썸·바이낸스 호가 메시지를 공통 OrderbookRecord로 정규화한다. µs 타임스탬프, 스냅샷 여부, 호가 정렬 방향을 규칙에 맞춘다.
//!
//! 요구사항
//! 1. normalize_bithumb_orderbook은 code에서 QUOTE-BASE 자산을 분리하고, units의 각 항목에서 bid_price/bid_size를 bids에, ask_price/ask_size를 asks에 넣으시오.
//! 2. 빗썸 timestamp는 10^14 이상이면 µs로 보고 1000으로 나눈 값을 event_ts_ms로 쓰시오. stream_type == "SNAPSHOT"이면 is_snapshot을 true로, level > 0.0이면 level을 Some(f64)로 기록하시오.
//! 3. normalize_binance_spot_depth는 bids를 가격 내림차순, asks를 가격 오름차순으로 정렬해 PriceLevel 목록으로 만드시오. 문자열이 f64로 파싱되지 않으면 None을 반환하시오.
//! 4. 바이낸스 spot depth는 is_snapshot=true, level=None, event_ts_ms=meta.received_ts_us.div_euclid(1000)으로 기록하시오.
//! 5. 두 함수 모두 exchange, market, base/quote/settle, received_ts_us, seq를 레코드에 채우시오.
//!
//! 제약 조건
//! - 구조체 정의와 함수 시그니처를 변경하지 마시오.
//! - prices가 NaN/무한대여도 정렬이 panic하지 않도록 total_cmp 또는 동등한 비교를 쓰시오.

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Exchange {
    Upbit,
    Bithumb,
    Binance,
}

#[derive(Debug, Clone, Copy)]
pub struct RecordMeta {
    pub received_ts_us: i64,
    pub seq: u64,
}

#[derive(Debug, Clone, PartialEq)]
pub struct PriceLevel {
    pub price: f64,
    pub qty: f64,
}

#[derive(Debug, Clone, PartialEq)]
pub struct OrderbookRecord {
    pub exchange: Exchange,
    pub market: String,
    pub base_asset: String,
    pub quote_asset: String,
    pub settle_asset: Option<String>,
    pub event_ts_ms: i64,
    pub received_ts_us: i64,
    pub is_snapshot: bool,
    pub level: Option<f64>,
    pub bids: Vec<PriceLevel>,
    pub asks: Vec<PriceLevel>,
    pub seq: u64,
}

#[derive(Debug, Clone)]
pub struct BithumbUnit {
    pub ask_price: f64,
    pub bid_price: f64,
    pub ask_size: f64,
    pub bid_size: f64,
}

#[derive(Debug, Clone)]
pub struct BithumbOrderbookMsg {
    pub code: String,
    pub timestamp: i64,
    pub level: f64,
    pub stream_type: String,
    pub units: Vec<BithumbUnit>,
}

#[derive(Debug, Clone)]
pub struct BinanceDepthMsg {
    pub symbol: String,
    pub bids: Vec<(String, String)>,
    pub asks: Vec<(String, String)>,
}

#[derive(Debug, Clone)]
pub struct InstrumentMeta {
    pub base_asset: String,
    pub quote_asset: String,
    pub settle_asset: Option<String>,
}

pub fn normalize_bithumb_orderbook(
    raw: &BithumbOrderbookMsg,
    meta: RecordMeta,
) -> OrderbookRecord {
    todo!()
}

pub fn normalize_binance_spot_depth(
    raw: &BinanceDepthMsg,
    instrument: &InstrumentMeta,
    meta: RecordMeta,
) -> Option<OrderbookRecord> {
    todo!()
}

// ---- 아래는 문제 풀이를 돕기 위해 미리 채워 둔 보조 코드입니다 ----
fn epoch_to_ms(value: i64) -> i64 {
    if value.abs() >= 100_000_000_000_000 {
        value.div_euclid(1_000)
    } else {
        value
    }
}

fn spot_assets(market: &str) -> (String, String, Option<String>) {
    match market.split_once('-') {
        Some((quote, base)) if !quote.is_empty() && !base.is_empty() => {
            (base.to_owned(), quote.to_owned(), Some(quote.to_owned()))
        }
        _ => (market.to_owned(), String::new(), None),
    }
}

fn parse_levels(levels: &[(String, String)]) -> Option<Vec<PriceLevel>> {
    let mut out = Vec::with_capacity(levels.len());
    for (price, qty) in levels {
        out.push(PriceLevel {
            price: price.parse::<f64>().ok()?,
            qty: qty.parse::<f64>().ok()?,
        });
    }
    Some(out)
}
