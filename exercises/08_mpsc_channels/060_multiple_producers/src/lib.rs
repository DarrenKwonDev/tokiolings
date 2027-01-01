//! Exercise 060 - Multiple Producers
//!
//! 학습 목표
//! 여러 생산자 태스크가 하나의 mpsc Receiver로 값을 보내게 하고, 원본 Sender를 drop해 종료를 보장한다.
//!
//! 요구사항
//! 1. inputs의 각 Vec마다 생산자 태스크를 spawn하시오.
//! 2. 각 생산자는 입력 v를 v*10으로 변환해 공유 채널로 보내시오.
//! 3. 원본 Sender를 drop한 뒤 채널이 닫힐 때까지 모든 값을 받아 오름차순으로 정렬해 반환하시오.
//! 4. 모든 생산자 태스크의 완료를 기다리시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::mpsc;

pub async fn merge_producers(inputs: Vec<Vec<i32>>) -> Vec<i32> {
    todo!()
}
