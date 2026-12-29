//! Exercise 016 - await 기본 사용
//!
//! 학습 목표
//! async fn이 반환한 Future를 await해 값을 꺼내고, 그 값을 조합한다.
//!
//! 요구사항
//! 1. value(1), value(2), value(3)을 각각 await하시오.
//! 2. 그 결과를 순서대로 담은 Vec<i32>를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 value 함수를 변경하지 마시오.

async fn value(n: i32) -> i32 {
    n * 2
}

pub async fn sequential_values() -> Vec<i32> {
    todo!()
}
