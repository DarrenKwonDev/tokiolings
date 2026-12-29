//! Exercise 055 - Sender clone
//!
//! 학습 목표
//! Sender::clone으로 생산자를 늘리고, 각 생산자가 보낸 메시지 수를 정확히 세어 반환한다.
//!
//! 요구사항
//! 1. producers개의 태스크를 만들고 각각 Sender clone을 넘기시오.
//! 2. id번째 생산자는 id를 per_producer번 보내시오.
//! 3. 원본 Sender를 drop하고 채널이 닫힐 때까지 모든 값을 받아 정렬해 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::mpsc;

pub async fn clone_senders(producers: usize, per_producer: usize) -> Vec<usize> {
    todo!()
}
