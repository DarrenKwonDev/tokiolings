//! Exercise 042 - Arc를 이용한 공유
//!
//! 학습 목표
//! Arc<Vec<u64>>를 Barrier로 동기화한 두 태스크에 공유해 합을 병렬 계산하고 strong_count를 관찰한다.
//!
//! 요구사항
//! 1. values를 Arc<Vec<u64>>로 감싸 두 태스크에 Arc::clone으로 공유하시오.
//! 2. 첫 태스크는 짝수 인덱스(0,2,4,...) 원소의 합, 둘째 태스크는 홀수 인덱스 원소의 합을 계산하시오.
//! 3. Barrier(3)으로 main과 두 태스크를 동기화하고, 대기 전에 읽은 Arc::strong_count를 owners로 반환하시오.
//! 4. 반환값은 (두 합의 합, owners)다.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - Vec을 태스크마다 복제하지 마시오.

use std::sync::Arc;

pub async fn arc_parallel_sums(values: Vec<u64>) -> (u64, usize) {
    todo!()
}
