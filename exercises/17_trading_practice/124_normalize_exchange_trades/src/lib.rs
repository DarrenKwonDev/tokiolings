//! Exercise 124 - 거래소 체결 메시지 정규화
//!
//! 학습 목표
//! 업비트·빗썸·바이낸스 체결 메시지를 공통 TradeRecord로 정규화한다. 타임스탬프 단위, 테이커 방향, 심볼 자산 분류 규칙을 맞춘다.
//!
//! 요구사항
//! 1. normalize_upbit_trade와 normalize_bithumb_trade는 code를 QUOTE-BASE로 나눠 base_asset, quote_asset, settle_asset을 채우시오(형식이 다르면 base=code, quote="", settle=None).
//! 2. 업비트·빗썸 trade_timestamp는 abs 값이 100_000_000_000_000 이상이면 µs로 보고 1000으로 나눈 값을 event_ts_ms로 쓰시오.
//! 3. 업비트·빗썸 ask_bid는 "BID"면 Side::Buy, "ASK"면 Side::Sell로 매핑하시오. trade_id는 sequential_id의 문자열이어야 하시오.
//! 4. normalize_binance_agg_trade는 price/qty를 f64로 파싱해 실패하면 None을 반환하시오. is_buyer_maker가 true면 Sell, false면 Buy이며 trade_id는 aggregate_trade_id 문자열이어야 하시오.
//! 5. 바이낸스 레코드의 base_asset/quote_asset/settle_asset은 instrument 메타데이터를 복사하고 market은 symbol을 쓰시오.
//! 6. 모든 레코드에 meta.received_ts_us와 meta.seq를 그대로 기록하시오.
//!
//! 제약 조건
//! - 구조체 정의와 함수 시그니처를 변경하지 마시오.
//! - 타임스탬프를 초 단위로 바꾸거나 수신 시각을 조작하지 마시오.

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Exchange {
    Upbit,
    Bithumb,
    Binance,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, Copy)]
pub struct RecordMeta {
    pub received_ts_us: i64,
    pub seq: u64,
}

#[derive(Debug, Clone, PartialEq)]
pub struct TradeRecord {
    pub exchange: Exchange,
    pub market: String,
    pub base_asset: String,
    pub quote_asset: String,
    pub settle_asset: Option<String>,
    pub event_ts_ms: i64,
    pub received_ts_us: i64,
    pub price: f64,
    pub qty: f64,
    pub side: Side,
    pub trade_id: String,
    pub seq: u64,
}

#[derive(Debug, Clone)]
pub struct UpbitTradeMsg {
    pub code: String,
    pub trade_price: f64,
    pub trade_volume: f64,
    pub ask_bid: String,
    pub trade_timestamp: i64,
    pub sequential_id: i64,
}

#[derive(Debug, Clone)]
pub struct BithumbTradeMsg {
    pub code: String,
    pub trade_price: f64,
    pub trade_volume: f64,
    pub ask_bid: String,
    pub trade_timestamp: i64,
    pub sequential_id: i64,
}

#[derive(Debug, Clone)]
pub struct BinanceAggTrade {
    pub symbol: String,
    pub price: String,
    pub qty: String,
    pub trade_time_ms: i64,
    pub aggregate_trade_id: i64,
    pub is_buyer_maker: bool,
}

#[derive(Debug, Clone)]
pub struct InstrumentMeta {
    pub base_asset: String,
    pub quote_asset: String,
    pub settle_asset: Option<String>,
}

pub fn normalize_upbit_trade(raw: &UpbitTradeMsg, meta: RecordMeta) -> TradeRecord {
    todo!()
}

pub fn normalize_bithumb_trade(raw: &BithumbTradeMsg, meta: RecordMeta) -> TradeRecord {
    todo!()
}

pub fn normalize_binance_agg_trade(
    raw: &BinanceAggTrade,
    instrument: &InstrumentMeta,
    meta: RecordMeta,
) -> Option<TradeRecord> {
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

fn side_from_ask_bid(ask_bid: &str) -> Side {
    match ask_bid {
        "BID" => Side::Buy,
        "ASK" => Side::Sell,
        _ => Side::Sell,
    }
}
