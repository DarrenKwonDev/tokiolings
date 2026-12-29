//! Exercise 032 - Runtime 직접 생성 및 block_on
//!
//! 학습 목표
//! #[tokio::main] 없이 Builder로 런타임을 만들고 block_on으로 async 코드를 실행한다.
//!
//! 요구사항
//! 1. new_current_thread 런타임을 직접 생성하고 enable_all을 호출하시오.
//! 2. block_on 안에서 value * 3 + 1을 계산하는 태스크를 spawn해 await하시오.
//! 3. 결과를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - #[tokio::main]을 사용하지 마시오.

pub fn run_once(value: u32) -> u32 {
    todo!()
}
