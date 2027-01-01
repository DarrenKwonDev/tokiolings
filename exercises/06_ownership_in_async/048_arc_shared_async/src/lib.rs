//! Exercise 048 - Arc를 이용한 공유
//!
//! 학습 목표
//! 읽기 전용 호가 스냅샷을 Arc로 공유해 두 tokio::spawn 태스크가 매수/매도 명목가를 병렬 계산한다.
//!
//! 요구사항
//! 1. BookSnapshot을 Arc로 감싸 매수/매도 계산 태스크 두 개에 Arc::clone을 넘기시오.
//! 2. 매수 태스크는 bids의 price * qty 합, 매도 태스크는 asks의 price * qty 합을 계산하시오.
//! 3. 두 태스크를 tokio::spawn하고 결과를 await해 DepthSummary로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 BookLevel, BookSnapshot, DepthSummary 정의를 변경하지 마시오.
//! - BookSnapshot의 Vec을 태스크마다 복제하지 마시오.

use std::sync::Arc;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct BookLevel {
    pub price: i64,
    pub qty: u64,
}

pub struct BookSnapshot {
    pub bids: Vec<BookLevel>,
    pub asks: Vec<BookLevel>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct DepthSummary {
    pub bid_notional: i64,
    pub ask_notional: i64,
}

pub async fn book_notional(snapshot: BookSnapshot) -> DepthSummary {
    todo!()
}
