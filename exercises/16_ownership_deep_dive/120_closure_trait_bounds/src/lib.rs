//! Exercise 120 - FnOnce·FnMut·Fn 경계 고르기
//!
//! 학습 목표
//! 클로저를 두 번 호출하는 함수와 한 번 소비하는 함수에 각각 FnMut과 FnOnce 경계를 맞춘다.
//!
//! 요구사항
//! 1. apply_twice가 컴파일되고, 같은 클로저를 두 번 호출해 f(f(x))를 반환하도록 경계를 고치시오.
//! 2. apply_twice는 호출할 때마다 내부 상태를 바꾸는 FnMut 클로저도 받아야 하오.
//! 3. format_consumed는 캡처한 String을 소유권째 소비하는 FnOnce 클로저도 받아 "<결과>" 형식으로 반환하시오.
//! 4. 함수 이름·인자 순서·반환 타입은 유지하시오.
//!
//! 제약 조건
//! - 함수 이름, 인자 개수/의미, 반환 타입을 바꾸지 마시오.
//! - 테스트를 피하려고 클로저를 호출하지 않거나 결과를 하드코딩하지 마시오.

pub fn apply_twice<F: FnOnce(i64) -> i64>(f: F, x: i64) -> i64 {
    f(f(x))
}

pub fn format_consumed<F: Fn() -> String>(f: F) -> String {
    format!("<{}>", f())
}
