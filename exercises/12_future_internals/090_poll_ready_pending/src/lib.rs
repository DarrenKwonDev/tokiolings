//! Exercise 090 - Poll::Ready / Poll::Pending
//!
//! 학습 목표
//! Countdown Future가 Pending을 반환할 때마다 waker.wake_by_ref()를 호출하고, 정확히 n번 Pending 후 Ready가 되는 것을 확인한다.
//!
//! 요구사항
//! 1. Countdown::new(n)은 remaining=n인 Future를 만드시오.
//! 2. poll에서 remaining == 0이면 Poll::Ready("liftoff")를 반환하시오.
//! 3. remaining > 0이면 remaining을 1 감소시키고 cx.waker().wake_by_ref()를 호출한 뒤 Poll::Pending을 반환하시오.
//!
//! 제약 조건
//! - 함수/타입 시그니처를 변경하지 마시오.
//! - unsafe를 사용하지 마시오.

use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct Countdown {
    remaining: u32,
}

impl Countdown {
    pub fn new(remaining: u32) -> Self {
        Self { remaining }
    }
}

impl Future for Countdown {
    type Output = &'static str;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<&'static str> {
        todo!()
    }
}
