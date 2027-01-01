//! Exercise 037 - #[tokio::main] 이해
//!
//! 학습 목표
//! #[tokio::main]이 붙은 동기 진입 함수가 런타임을 만들고 async 본문을 block_on하는 것을 확인하며, 그 안에서 주문 배치를 태스크로 처리한다.
//!
//! 요구사항
//! 1. #[tokio::main]이 붙은 settle_orders 안에서 orders를 소유한 태스크를 tokio::spawn으로 실행하시오.
//! 2. 태스크 안에서 qty가 0인 주문은 Err를 반환하고, 아니면 전체 명목가 합계(qty * price)를 u64로 반환하시오.
//! 3. 태스크 결과를 await해 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처, Order 정의, #[tokio::main] 속성을 변경하지 마시오.

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub qty: u64,
    pub price: u64,
}

#[tokio::main]
pub async fn settle_orders(orders: Vec<Order>) -> Result<u64, &'static str> {
    todo!()
}
