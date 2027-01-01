//! Exercise 082 - Semaphore
//!
//! 학습 목표
//! Semaphore의 permit을 직접 acquire/drop하며 용량 초과와 반납 후 재획득을 확인한다.
//!
//! 요구사항
//! 1. 용량 2인 Semaphore를 만드시오.
//! 2. permit 두 개를 획득한 상태에서 세 번째 try_acquire가 성공하는지 기록하시오.
//! 3. permit 하나를 drop한 뒤 다시 try_acquire가 성공하는지 기록하시오.
//! 4. (세 번째 성공 여부, 반납 후 성공 여부)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::Semaphore;

pub async fn permit_probe() -> (bool, bool) {
    todo!()
}
