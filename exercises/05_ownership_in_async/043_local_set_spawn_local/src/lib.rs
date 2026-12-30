//! Exercise 043 - LocalSet과 spawn_local
//!
//! 학습 목표
//! LocalSet::spawn_local로 !Send인 Rc를 공유하는 로컬 태스크 두 개를 실행해 거래소별 라우팅 수량을 집계한다.
//!
//! 요구사항
//! 1. routes를 Rc<Vec<Route>>로 감싸 두 spawn_local 태스크에 Rc::clone으로 공유하시오.
//! 2. 한 태스크는 Venue::Primary 수량 합, 다른 태스크는 Venue::Backup 수량 합을 계산하시오.
//! 3. LocalSet::run_until 안에서 두 JoinHandle을 await해 (primary_qty, backup_qty)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Venue, Route 정의를 변경하지 마시오.
//! - tokio::spawn을 사용하지 마시오.

use std::rc::Rc;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Venue {
    Primary,
    Backup,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Route {
    pub venue: Venue,
    pub qty: u64,
}

pub async fn local_routing_totals(routes: Vec<Route>) -> (u64, u64) {
    todo!()
}
