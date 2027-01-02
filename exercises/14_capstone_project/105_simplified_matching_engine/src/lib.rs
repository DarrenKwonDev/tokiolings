//! Exercise 105 - Simplified Matching Engine
//!
//! 학습 목표
//! BTreeMap 가격 레벨과 VecDeque 시간 우선순위로 limit order book을 구현하고, maker 가격 체결·부분 체결·취소를 정확히 처리한다.
//!
//! 요구사항
//! 1. OrderBook::new, submit, best_bid, best_ask, open_orders, cancel을 구현하시오.
//! 2. submit은 교차하는 반대편 최우선 호가부터 price-time 우선순위로 체결하고, 체결 가격은 maker의 가격으로 기록하시오.
//! 3. 체결 후 남은 taker 수량은 자신의 limit 가격으로 호가에 추가하시오.
//! 4. 체결된 maker가 부분 수량을 남기면 같은 가격 레벨의 맨 앞에 남기시오.
//! 5. qty == 0인 주문은 체결/호가 등록 없이 MatchResult { trades: [], remaining_qty: 0 }을 반환하시오.
//! 6. cancel(id)은 해당 주문을 찾아 제거해 Some(order)를 반환하고, 없으면 None을 반환하시오.
//!
//! 제약 조건
//! - 공개 타입과 메서드 시그니처를 변경하지 마시오.
//! - unsafe를 사용하지 마시오.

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
        let _ = order;
        todo!()
    }

    pub fn best_bid(&self) -> Option<i64> {
        self.best_price(Side::Buy)
    }

    pub fn best_ask(&self) -> Option<i64> {
        self.best_price(Side::Sell)
    }

    pub fn open_orders(&self) -> usize {
        todo!()
    }

    pub fn cancel(&mut self, id: u64) -> Option<Order> {
        let _ = id;
        todo!()
    }
}
