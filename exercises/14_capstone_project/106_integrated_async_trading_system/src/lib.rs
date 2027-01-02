//! Exercise 106 - Integrated Async Trading System
//!
//! 학습 목표
//! Market Data Producer부터 Strategy, OMS, Matching Engine, Execution Report, Backpressure, Graceful Shutdown까지 하나의 비동기 거래 시스템으로 통합한다.
//!
//! 요구사항
//! 1. SystemConfig의 threshold, order_qty, reference_price가 0 이하이면 Err를 반환하시오.
//! 2. MarketTick을 broadcast로 fan-out하고, recorder와 strategy 두 구독자가 모두 정상 종료해야 하시오.
//! 3. Strategy: price >= reference_price + threshold이면 Buy, price <= reference_price - threshold이면 Sell 주문을 id 1부터 순서대로 생성해 bounded order 채널에 send().await로 보내시오. 주문 가격은 tick.price, 수량은 order_qty다.
//! 4. OMS: price <= 0, qty == 0, 중복 id를 Rejected로 거부하고, 유효 주문은 Accepted 후 engine에 제출해 Fill/Rested 보고를 내시오.
//! 5. Matching Engine: price-time priority로 체결하고 체결 가격은 maker 가격, 남은 taker 수량은 호가에 rest시키시오.
//! 6. 종료 시 order 채널이 닫히면 OMS가 engine에 Shutdown을 보내 최종 best_bid/best_ask/open_orders를 받아 summary에 포함하시오.
//! 7. TradingSummary의 ticks_processed, market_prices, orders_submitted, orders_rejected, reports, trades, final_best_bid, final_best_ask, open_orders, subscribers_completed를 정확히 채우시오.
//!
//! 제약 조건
//! - 공개 타입과 함수 시그니처를 변경하지 마시오.
//! - 외부 네트워크, 실제 거래소 API, 실제 자금을 사용하지 마시오.
//! - bounded order channel에서 주문을 버리지 마시오.

use std::collections::{BTreeMap, HashSet, VecDeque};
use tokio::sync::{broadcast, mpsc, oneshot};
use tokio::time::{timeout, Duration};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MarketTick {
    pub seq: u64,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Trade {
    pub taker_id: u64,
    pub maker_id: u64,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ExecutionReport {
    Accepted { order_id: u64 },
    Rejected { order_id: u64, reason: String },
    Fill { order_id: u64, maker_order_id: u64, price: i64, qty: u64 },
    Rested { order_id: u64, remaining: u64 },
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SystemConfig {
    pub reference_price: i64,
    pub threshold: i64,
    pub order_qty: u64,
    pub market_capacity: usize,
    pub order_capacity: usize,
}

#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct TradingSummary {
    pub ticks_processed: usize,
    pub market_prices: Vec<i64>,
    pub orders_submitted: usize,
    pub orders_rejected: usize,
    pub reports: Vec<ExecutionReport>,
    pub trades: Vec<Trade>,
    pub final_best_bid: Option<i64>,
    pub final_best_ask: Option<i64>,
    pub open_orders: usize,
    pub subscribers_completed: usize,
}

// ----- internal matching engine -------------------------------------------

struct MatchResult {
    trades: Vec<Trade>,
    remaining_qty: u64,
}

#[derive(Default)]
struct OrderBook {
    bids: BTreeMap<i64, VecDeque<Order>>,
    asks: BTreeMap<i64, VecDeque<Order>>,
}

impl OrderBook {
    fn new() -> Self {
        Self::default()
    }

    fn book_mut(&mut self, side: Side) -> &mut BTreeMap<i64, VecDeque<Order>> {
        match side {
            Side::Buy => &mut self.bids,
            Side::Sell => &mut self.asks,
        }
    }

    fn best_price(&self, side: Side) -> Option<i64> {
        match side {
            Side::Buy => self.bids.keys().next_back().copied(),
            Side::Sell => self.asks.keys().next().copied(),
        }
    }

    fn crosses(taker_side: Side, taker_limit: i64, maker_price: i64) -> bool {
        match taker_side {
            Side::Buy => taker_limit >= maker_price,
            Side::Sell => taker_limit <= maker_price,
        }
    }

    fn submit(&mut self, order: Order) -> MatchResult {
        let mut remaining = order.qty;
        let mut trades = Vec::new();
        if remaining == 0 {
            return MatchResult { trades, remaining_qty: 0 };
        }
        let resting_side = match order.side {
            Side::Buy => Side::Sell,
            Side::Sell => Side::Buy,
        };
        while remaining > 0 {
            let Some(best_price) = self.best_price(resting_side) else {
                break;
            };
            if !Self::crosses(order.side, order.price, best_price) {
                break;
            }
            let maker = {
                let book = self.book_mut(resting_side);
                let level = book.get_mut(&best_price).expect("best level exists");
                let maker = level.pop_front().expect("level is non-empty");
                if level.is_empty() {
                    book.remove(&best_price);
                }
                maker
            };
            let fill_qty = remaining.min(maker.qty);
            trades.push(Trade {
                taker_id: order.id,
                maker_id: maker.id,
                price: maker.price,
                qty: fill_qty,
            });
            remaining -= fill_qty;
            let leftover = maker.qty - fill_qty;
            if leftover > 0 {
                let mut resting = maker;
                resting.qty = leftover;
                self.book_mut(resting_side)
                    .entry(best_price)
                    .or_default()
                    .push_front(resting);
            }
        }
        if remaining > 0 {
            let resting = Order {
                id: order.id,
                side: order.side,
                price: order.price,
                qty: remaining,
            };
            self.book_mut(order.side)
                .entry(order.price)
                .or_default()
                .push_back(resting);
        }
        MatchResult { trades, remaining_qty: remaining }
    }

    fn best_bid(&self) -> Option<i64> {
        self.best_price(Side::Buy)
    }

    fn best_ask(&self) -> Option<i64> {
        self.best_price(Side::Sell)
    }

    fn open_orders(&self) -> usize {
        self.bids.values().map(VecDeque::len).sum::<usize>()
            + self.asks.values().map(VecDeque::len).sum::<usize>()
    }
}

// ----- internal task protocol ---------------------------------------------

#[derive(Debug)]
struct EngineSnapshot {
    best_bid: Option<i64>,
    best_ask: Option<i64>,
    open_orders: usize,
}

enum EngineCommand {
    Submit(Order),
    Shutdown { reply: oneshot::Sender<EngineSnapshot> },
}

struct EngineEvent {
    order_id: u64,
    result: MatchResult,
}

// ----- public entry point --------------------------------------------------

// ----- public entry point --------------------------------------------------

pub async fn run_trading_system(
    ticks: Vec<MarketTick>,
    config: SystemConfig,
) -> Result<TradingSummary, String> {
    timeout(Duration::from_secs(10), run_inner(ticks, config))
        .await
        .map_err(|_| "trading system shutdown timed out".to_string())?
}

async fn run_inner(
    ticks: Vec<MarketTick>,
    config: SystemConfig,
) -> Result<TradingSummary, String> {
    let _ = (ticks, config);
    todo!()
}
