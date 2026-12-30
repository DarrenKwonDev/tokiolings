//! Exercise 003 - move closure와 소유권 이전
//!
//! 학습 목표
//! 참조를 캡처한 클로저가 'static 요구사항을 만족하지 못하는 이유를 이해하고 move로 소유권을 이전한다.
//!
//! 요구사항
//! 1. 주어진 함수가 컴파일되도록 수정하시오.
//! 2. 원본 String을 복제하지 말고 소유권째 새 스레드로 옮기시오.
//! 3. 새 스레드에서 원본 문자열과 그 스레드의 ThreadId를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 문자열을 clone하거나 호출 스레드에서 값을 반환하지 마시오.

use std::thread::{self, ThreadId};

pub fn move_string_into_thread(text: String) -> (String, ThreadId) {
    let borrowed = &'static text;
    let handle = thread::spawn(move || (borrowed.clone(), thread::current().id()));
    handle.join().expect("worker thread panicked")
}
