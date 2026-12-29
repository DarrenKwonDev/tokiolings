//! Exercise 011 - Future의 Output
//!
//! 학습 목표
//! 서로 다른 Output 타입을 가진 Future들을 await해 하나의 튜플로 수집한다.
//!
//! 요구사항
//! 1. number(), label(), flag()를 각각 await하시오.
//! 2. 그 Output들을 (i32, &'static str, bool) 튜플로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 세 async fn을 변경하지 마시오.

async fn number() -> i32 {
    40 + 2
}

async fn label() -> &'static str {
    "tokio"
}

async fn flag() -> bool {
    true
}

pub async fn collect_outputs() -> (i32, &'static str, bool) {
    todo!()
}
