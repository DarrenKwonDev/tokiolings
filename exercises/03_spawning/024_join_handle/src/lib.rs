//! Exercise 024 - JoinHandle
//!
//! 학습 목표
//! 두 JoinHandle을 await해 두 태스크의 결과를 순서대로 수집한다.
//!
//! 요구사항
//! 1. 전달받은 두 JoinHandle의 결과를 각각 await하시오.
//! 2. (a의 결과, b의 결과) 튜플을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 핸들을 drop하거나 abort하지 마시오.

use tokio::task::JoinHandle;

pub async fn join_two_handles(a: JoinHandle<u32>, b: JoinHandle<u32>) -> (u32, u32) {
    (a.await.unwrap(), b.await.unwrap())
}
