//! Exercise 024 - 빌린 매개변수를 스레드로
//!
//! 학습 목표
//! &str 매개변수를 spawn 클로저로 옮기려면 먼저 소유 String(to_owned)을 만들어야 한다는 것을 고친다.
//!
//! 요구사항
//! 1. format_ticket이 컴파일되도록 수정하시오.
//! 2. ticket 문자열은 반드시 spawn한 워커 스레드 안에서 조립하시오.
//! 3. 심볼과 방향 문자열은 스레드로 넘기기 전에 소유 데이터로 바꾸시오.
//! 4. 워커 스레드의 ThreadId를 함께 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 호출한 스레드에서 format!을 실행하지 마시오.

use std::thread::{self, ThreadId};

pub fn format_ticket(symbol: &str, side: &str, qty: u64) -> (String, ThreadId) {
    let handle = thread::spawn(move || {
        (format!("{side} {qty} {symbol}"), thread::current().id())
    });
    handle.join().expect("ticket thread panicked")
}
