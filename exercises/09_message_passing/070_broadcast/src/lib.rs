//! Exercise 070 - broadcast
//!
//! 학습 목표
//! broadcast 채널로 하나의 값 스트림을 여러 구독자에게 복사해 전달한다.
//!
//! 요구사항
//! 1. capacity가 0이면 1로 간주하시오.
//! 2. subscribers명의 구독자를 만들고 각자 태스크에서 sender가 닫힐 때까지 받은 값을 순서대로 Vec<i32>로 모으시오.
//! 3. values를 순서대로 broadcast하고 Sender를 drop한 뒤 모든 구독자 결과를 반환하시오.
//! 4. subscribers가 0이면 Ok(vec![])를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::broadcast;

pub async fn broadcast_values(
    values: Vec<i32>,
    subscribers: usize,
    capacity: usize,
) -> Result<Vec<Vec<i32>>, String> {
    todo!()
}
