//! Exercise 059 - send와 recv
//!
//! 학습 목표
//! 생산자 태스크가 bounded 채널로 값을 보내고 소비자가 모두 받는 기본 파이프라인을 만든다.
//!
//! 요구사항
//! 1. capacity 4인 채널을 만드시오.
//! 2. 생산자 태스크에서 values의 각 v를 v*3으로 변환해 순서대로 보내시오.
//! 3. 소비자는 채널이 닫힐 때까지 모든 값을 받아 Vec<i32>로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::mpsc;

pub async fn pipeline(values: Vec<i32>) -> Vec<i32> {
    todo!()
}
