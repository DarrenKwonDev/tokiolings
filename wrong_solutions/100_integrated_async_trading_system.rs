// Representative WRONG solution for Exercise 100 - Integrated Async Trading System
// This file exists only for grader verification; it must fail the tests.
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

pub async fn run_trading_system(
    ticks: Vec<MarketTick>,
    config: SystemConfig,
) -> Result<TradingSummary, String> {
    timeout(Duration::from_secs(10), run_inner(ticks, config))
        .await
        .map_err(|_| "trading system shutdown timed out".to_string())?
}

async fn run_inner(ticks: Vec<MarketTick>, config: SystemConfig) -> Result<TradingSummary, String> {
    if config.threshold <= 0 {
        return Err("invalid config: threshold must be positive".to_string());
    }
    if config.order_qty == 0 {
        return Err("invalid config: order_qty must be positive".to_string());
    }
    if config.reference_price <= 0 {
        return Err("invalid config: reference_price must be positive".to_string());
    }

    // Keep enough market-data buffer that the strategy never lags in this system.
    let market_capacity = ticks.len().max(config.market_capacity).max(1);
    let order_capacity = config.order_capacity.max(1);

    let (market_tx, _) = broadcast::channel::<MarketTick>(market_capacity);
    let (order_tx, mut order_rx) = mpsc::channel::<Order>(order_capacity);
    let (report_tx, mut report_rx) = mpsc::channel::<ExecutionReport>(order_capacity.max(8));
    let (engine_cmd_tx, mut engine_cmd_rx) = mpsc::channel::<EngineCommand>(1);
    let (engine_event_tx, engine_event_rx) = mpsc::channel::<EngineEvent>(1);

    // Execution report collector: ends when OMS drops report_tx.
    let collector = tokio::spawn(async move {
        let mut reports = Vec::new();
        while let Some(report) = report_rx.recv().await {
            reports.push(report);
        }
        reports
    });

    // Market data subscriber #1: recorder.
    let mut recorder_rx = market_tx.subscribe();
    let recorder = tokio::spawn(async move {
        let mut prices = Vec::new();
        loop {
            match recorder_rx.recv().await {
                Ok(tick) => prices.push(tick.price),
                Err(broadcast::error::RecvError::Lagged(_)) => {}
                Err(broadcast::error::RecvError::Closed) => break,
            }
        }
        prices
    });

    // Market data subscriber #2: strategy. It owns the only order Sender.
    let mut strategy_rx = market_tx.subscribe();
    let strategy_config = config.clone();
    let strategy = tokio::spawn(async move {
        let mut next_id = 1u64;
        let mut submitted = 0usize;
        loop {
            match strategy_rx.recv().await {
                Ok(tick) => {
                    let side = if tick.price
                        >= strategy_config.reference_price + strategy_config.threshold
                    {
                        Some(Side::Buy)
                    } else if tick.price
                        <= strategy_config.reference_price - strategy_config.threshold
                    {
                        Some(Side::Sell)
                    } else {
                        None
                    };
                    if let Some(side) = side {
                        let order = Order {
                            id: next_id,
                            side,
                            price: tick.price,
                            qty: strategy_config.order_qty,
                        };
                        next_id += 1;
                        // Backpressure: if OMS is behind, wait for queue capacity.
                        // Wrong overload policy: drop the order if the bounded
                        // queue is full instead of awaiting capacity.
                        if order_tx.try_send(order).is_ok() {
                            submitted += 1;
                        }
                    }
                }
                Err(broadcast::error::RecvError::Lagged(_)) => {
                    return Err("strategy market data subscriber lagged".to_string());
                }
                Err(broadcast::error::RecvError::Closed) => break,
            }
        }
        // order_tx drops here, closing the OMS input channel.
        Ok::<usize, String>(submitted)
    });

    // Matching engine task: owns the order book.
    let engine_task = tokio::spawn(async move {
        let mut book = OrderBook::new();
        while let Some(command) = engine_cmd_rx.recv().await {
            match command {
                EngineCommand::Submit(order) => {
                    let order_id = order.id;
                    let result = book.submit(order);
                    if engine_event_tx
                        .send(EngineEvent { order_id, result })
                        .await
                        .is_err()
                    {
                        break;
                    }
                }
                EngineCommand::Shutdown { reply } => {
                    let _ = reply.send(EngineSnapshot {
                        best_bid: book.best_bid(),
                        best_ask: book.best_ask(),
                        open_orders: book.open_orders(),
                    });
                    break;
                }
            }
        }
    });

    // OMS task: validates orders, talks to the engine, emits reports.
    let oms = tokio::spawn(async move {
        let mut seen_ids = HashSet::new();
        let mut rejected = 0usize;
        let mut engine_event_rx = engine_event_rx;
        while let Some(order) = order_rx.recv().await {
            let order_id = order.id;
            let rejection = if order.price <= 0 {
                Some("invalid price")
            } else if order.qty == 0 {
                Some("invalid qty")
            } else if !seen_ids.insert(order_id) {
                Some("duplicate id")
            } else {
                None
            };
            if let Some(reason) = rejection {
                rejected += 1;
                report_tx
                    .send(ExecutionReport::Rejected {
                        order_id,
                        reason: reason.to_string(),
                    })
                    .await
                    .map_err(|_| "report collector stopped".to_string())?;
                continue;
            }

            report_tx
                .send(ExecutionReport::Accepted { order_id })
                .await
                .map_err(|_| "report collector stopped".to_string())?;

            engine_cmd_tx
                .send(EngineCommand::Submit(order))
                .await
                .map_err(|_| "engine stopped".to_string())?;
            let event = engine_event_rx
                .recv()
                .await
                .ok_or_else(|| "engine stopped before sending result".to_string())?;
            if event.order_id != order_id {
                return Err("engine event order mismatch".to_string());
            }
            for trade in &event.result.trades {
                report_tx
                    .send(ExecutionReport::Fill {
                        order_id,
                        maker_order_id: trade.maker_id,
                        price: trade.price,
                        qty: trade.qty,
                    })
                    .await
                    .map_err(|_| "report collector stopped".to_string())?;
            }
            if event.result.remaining_qty > 0 {
                report_tx
                    .send(ExecutionReport::Rested {
                        order_id,
                        remaining: event.result.remaining_qty,
                    })
                    .await
                    .map_err(|_| "report collector stopped".to_string())?;
            }
        }

        // All order senders are gone. Ask the engine for a final snapshot, then exit.
        let (reply_tx, reply_rx) = oneshot::channel();
        engine_cmd_tx
            .send(EngineCommand::Shutdown { reply: reply_tx })
            .await
            .map_err(|_| "engine stopped before shutdown".to_string())?;
        drop(engine_cmd_tx);
        let snapshot = reply_rx
            .await
            .map_err(|_| "engine dropped shutdown reply".to_string())?;
        // report_tx drops here, closing the collector.
        Ok::<(usize, EngineSnapshot), String>((rejected, snapshot))
    });

    // Market data producer. Yielding between ticks lets subscribers run as data arrives.
    for tick in ticks {
        if market_tx.send(tick).is_err() {
            break;
        }
    }
    drop(market_tx);

    let submitted = strategy
        .await
        .map_err(|e| format!("strategy task failed: {e}"))??;
    let (rejected, snapshot) = oms.await.map_err(|e| format!("OMS task failed: {e}"))??;
    engine_task
        .await
        .map_err(|e| format!("engine task failed: {e}"))?;
    let market_prices = recorder
        .await
        .map_err(|e| format!("recorder task failed: {e}"))?;
    let reports = collector
        .await
        .map_err(|e| format!("collector task failed: {e}"))?;

    let trades: Vec<Trade> = reports
        .iter()
        .filter_map(|report| match report {
            ExecutionReport::Fill {
                order_id,
                maker_order_id,
                price,
                qty,
            } => Some(Trade {
                taker_id: *order_id,
                maker_id: *maker_order_id,
                price: *price,
                qty: *qty,
            }),
            _ => None,
        })
        .collect();

    Ok(TradingSummary {
        ticks_processed: market_prices.len(),
        market_prices,
        orders_submitted: submitted,
        orders_rejected: rejected,
        reports,
        trades,
        final_best_bid: snapshot.best_bid,
        final_best_ask: snapshot.best_ask,
        open_orders: snapshot.open_orders,
        // Recorder and strategy both observed a clean Closed after draining.
        subscribers_completed: 2,
    })
}
