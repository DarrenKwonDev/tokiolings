//! Exercise 031 - #[tokio::main] 이해
//!
//! 학습 목표
//! #[tokio::main]이 붙은 async 함수가 동기 함수로 변환되어 런타임을 만들고 block_on한다는 것을 확인한다.
//!
//! 요구사항
//! 1. #[tokio::main]이 붙은 exercise 함수 안에서 tokio::spawn으로 6 * 7을 계산하는 태스크를 만드시오.
//! 2. 그 결과를 await해 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - #[tokio::main] 속성을 제거하지 마시오.

#[tokio::main]
pub async fn exercise() -> u32 {
    todo!()
}
