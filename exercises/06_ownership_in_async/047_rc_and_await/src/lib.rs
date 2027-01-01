//! Exercise 047 - Rc와 await
//!
//! 학습 목표
//! Rc를 공유한 두 로컬 Future를 tokio::join!으로 실행해 매수/매도 수량을 집계한다 (!Send 컨텍스트).
//!
//! 요구사항
//! 1. orders를 Rc<Vec<Order>>로 감싸 두 async 블록에 Rc::clone으로 공유하시오.
//! 2. 한 블록은 Side::Buy 주문의 qty 합, 다른 블록은 Side::Sell 주문의 qty 합을 계산하시오.
//! 3. 두 블록을 tokio::join!으로 실행해 (buy_qty, sell_qty)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Side, Order 정의를 변경하지 마시오.
//! - tokio::spawn을 사용하지 마시오.
//! - 입력 Vec을 복제하지 마시오.

use std::rc::Rc;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub side: Side,
    pub qty: u64,
}

pub async fn local_order_totals(orders: Vec<Order>) -> (u64, u64) {
    todo!()
}
