//! Exercise 025 - move는 참조를 소유로 만들지 않는다
//!
//! 학습 목표
//! 이미 move를 쓰고 있는데도 컴파일되지 않는 클로저를 보고, 옮겨지는 것이 참조 바인딩이라는 점을 찾아 고친다.
//!
//! 요구사항
//! 1. limits_fingerprint가 컴파일되도록 수정하시오.
//! 2. Limits의 어떤 필드도 복사해서 스레드에 따로 넘기지 말고 Limits 전체를 스레드로 옮기시오.
//! 3. 지문 계산은 반드시 spawn한 워커 스레드 안에서 하시오.
//! 4. max_order_qty * 31 + max_open_orders 결과와 워커 ThreadId를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Limits 정의를 변경하지 마시오.
//! - Limits에 Clone을 추가하지 마시오.

use std::thread::{self, ThreadId};

#[derive(Debug)]
pub struct Limits {
    pub max_order_qty: u64,
    pub max_open_orders: u32,
}

pub fn limits_fingerprint(limits: Limits) -> (u64, ThreadId) {
    let borrowed = &limits;
    let handle = thread::spawn(move || {
        let fp = borrowed.max_order_qty * 31 + u64::from(borrowed.max_open_orders);
        (fp, thread::current().id())
    });
    handle.join().expect("limits thread panicked")
}
