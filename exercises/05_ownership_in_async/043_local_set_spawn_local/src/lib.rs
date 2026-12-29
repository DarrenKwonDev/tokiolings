//! Exercise 043 - LocalSet과 spawn_local
//!
//! 학습 목표
//! LocalSet::spawn_local로 !Send인 Rc를 사용하는 로컬 태스크를 만들고 결과를 수집한다.
//!
//! 요구사항
//! 1. LocalSet을 만들고 run_until 안에서 두 개의 spawn_local 태스크를 실행하시오.
//! 2. 각 태스크는 Rc<Vec<u32>>의 전체 합을 계산하시오.
//! 3. 두 합을 더한 값과 두 태스크가 Rc를 들고 있을 때의 Rc::strong_count를 (total, owners)로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - tokio::spawn을 사용하지 마시오.

use std::rc::Rc;

pub async fn local_tasks(values: Vec<u32>) -> (u32, usize) {
    todo!()
}
