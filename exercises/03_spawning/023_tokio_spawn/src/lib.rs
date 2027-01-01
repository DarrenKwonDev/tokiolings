//! Exercise 023 - tokio::spawn
//!
//! 학습 목표
//! tokio::spawn으로 주문 요청을 소유한 태스크를 실행하고, 검증 결과와 명목가를 JoinHandle로 받는다.
//!
//! 요구사항
//! 1. OrderRequest를 소유한 태스크를 tokio::spawn으로 실행하시오.
//! 2. 태스크 안에서 qty가 0인지 검증하고, 유효하면 symbol과 qty * limit_price를 AcceptedOrder로 반환하시오.
//! 3. 태스크가 반환한 결과를 await해 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 OrderRequest, AcceptedOrder 정의를 변경하지 마시오.

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct OrderRequest {
    pub symbol: String,
    pub qty: u64,
    pub limit_price: i64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AcceptedOrder {
    pub symbol: String,
    pub qty: u64,
    pub notional: i64,
}

pub async fn process_order(request: OrderRequest) -> Result<AcceptedOrder, &'static str> {
    let handle = tokio::spawn(async move || {
        if request.qty == 0 {
            return Err("qty must be positive");
        } else {
            return Ok(AcceptedOrder {
                symbol: request.symbol,
                qty: request.qty,
                notional: request.qty as i64 * request.limit_price,
            });
        }
    });
    handle.await.expect("task panicked")
}
