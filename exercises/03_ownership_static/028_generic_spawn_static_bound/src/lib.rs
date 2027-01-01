//! Exercise 028 - 제네릭 spawn의 'static 경계
//!
//! 학습 목표
//! 제네릭으로 클로저를 스레드에 넘길 때 F와 T에 필요한 Send + 'static 경계를 컴파일러의 도움으로 직접 작성한다.
//!
//! 요구사항
//! 1. spawn_and_collect가 컴파일되도록 where 절에 필요한 경계를 추가하시오.
//! 2. 함수 매개변수와 반환 타입, 함수 본문(클로저는 워커 스레드에서 실행 후 ThreadId 반환)은 유지하시오.
//! 3. F가 참조를 빌린 클로저일 수 없도록 'static 경계를 명시하시오.
//! 4. F의 반환값 T도 스레드에서 호출자로 이동하므로 Send + 'static을 요구하시오.
//!
//! 제약 조건
//! - 함수 매개변수와 반환 타입은 변경하지 마시오.
//! - f를 호출자 스레드에서 실행하도록 본문을 바꾸지 마시오.

use std::thread::{self, ThreadId};

pub fn spawn_and_collect<F, T>(f: F) -> (T, ThreadId)
where
    F: FnOnce() -> T,
{
    let handle = thread::spawn(move || (f(), thread::current().id()));
    handle.join().expect("worker thread panicked")
}
