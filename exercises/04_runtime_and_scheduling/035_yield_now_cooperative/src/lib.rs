//! Exercise 035 - yield_now와 협력적 스케줄링
//!
//! 학습 목표
//! yield_now().await가 다른 Future에게 실행 기회를 넘겨 실행 순서가 섞이게 만든다는 것을 관찰한다.
//!
//! 요구사항
//! 1. A 블록은 steps번 반복하며 "A"를 기록하고 매 반복마다 yield_now().await 하시오.
//! 2. B 블록은 "B"를 한 번 기록하시오.
//! 3. 두 블록을 join!하고 로그 벡터를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - spawn을 사용하지 않고 join!으로 두 async 블록을 진행시키시오.

use std::sync::{Arc, Mutex};

pub async fn interleave(steps: usize) -> Vec<&'static str> {
    todo!()
}
