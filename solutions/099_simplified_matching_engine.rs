// Reference solution for Exercise 099 - Simplified Matching Engine
use std::collections::{BTreeMap, VecDeque};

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
pub struct MatchResult {
    pub trades: Vec<Trade>,
    pub remaining_qty: u64,
}

#[derive(Default)]
pub struct OrderBook {
    bids: BTreeMap<i64, VecDeque<Order>>,
    asks: BTreeMap<i64, VecDeque<Order>>,
}

impl OrderBook {
    pub fn new() -> Self {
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
            // Highest bid wins.
            Side::Buy => self.bids.keys().next_back().copied(),
            // Lowest ask wins.
            Side::Sell => self.asks.keys().next().copied(),
        }
    }

    fn crosses(taker_side: Side, taker_limit: i64, maker_price: i64) -> bool {
        match taker_side {
            Side::Buy => taker_limit >= maker_price,
            Side::Sell => taker_limit <= maker_price,
        }
    }

    pub fn submit(&mut self, order: Order) -> MatchResult {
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
                let level = book
                    .get_mut(&best_price)
                    .expect("best price level must exist");
                let maker = level.pop_front().expect("price level must be non-empty");
                if level.is_empty() {
                    book.remove(&best_price);
                }
                maker
            };

            let fill_qty = remaining.min(maker.qty);
            trades.push(Trade {
                taker_id: order.id,
                maker_id: maker.id,
                // Execution happens at the resting maker's price, not the taker's limit.
                price: maker.price,
                qty: fill_qty,
            });
            remaining -= fill_qty;

            let maker_leftover = maker.qty - fill_qty;
            if maker_leftover > 0 {
                let mut resting = maker;
                resting.qty = maker_leftover;
                // Time priority: the partially filled maker stays at the front.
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

        MatchResult {
            trades,
            remaining_qty: remaining,
        }
    }

    pub fn best_bid(&self) -> Option<i64> {
        self.best_price(Side::Buy)
    }

    pub fn best_ask(&self) -> Option<i64> {
        self.best_price(Side::Sell)
    }

    pub fn open_orders(&self) -> usize {
        self.bids.values().map(VecDeque::len).sum::<usize>()
            + self.asks.values().map(VecDeque::len).sum::<usize>()
    }

    pub fn cancel(&mut self, id: u64) -> Option<Order> {
        for side in [Side::Buy, Side::Sell] {
            let book = self.book_mut(side);
            let mut removed = None;
            let mut empty_price = None;
            for (price, level) in book.iter_mut() {
                if let Some(position) = level.iter().position(|order| order.id == id) {
                    removed = level.remove(position);
                    if level.is_empty() {
                        empty_price = Some(*price);
                    }
                    break;
                }
            }
            if let Some(price) = empty_price {
                book.remove(&price);
            }
            if removed.is_some() {
                return removed;
            }
        }
        None
    }
}
