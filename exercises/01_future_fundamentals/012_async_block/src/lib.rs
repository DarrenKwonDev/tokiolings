//! Exercise 012 - async block
//!
//! 학습 목표
//! async 블록으로 Future를 만들고 await해 결과를 얻는다.
//!
//! 요구사항
//! 1. async 블록 안에서 a + b를 계산하는 Future를 만드시오.
//! 2. 그 Future를 await해 결과를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

pub async fn sum_with_block(a: i32, b: i32) -> i32 {
    async { a + b }.await
}
