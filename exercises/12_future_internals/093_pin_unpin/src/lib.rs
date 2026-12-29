//! Exercise 093 - Pin과 Unpin 기초
//!
//! 학습 목표
//! PhantomPinned로 !Unpin인 Future를 정의하고, Box::pin으로 고정한 뒤 Cell을 통해 상태를 갱신한다.
//!
//! 요구사항
//! 1. PinnedCountdown::new(start)는 remaining=start, _pin=PhantomPinned인 값을 만드시오.
//! 2. poll에서 remaining == 0이면 Poll::Ready(0)을 반환하시오.
//! 3. remaining > 0이면 remaining을 1 감소시키고 wake_by_ref() 후 Poll::Pending을 반환하시오.
//!
//! 제약 조건
//! - 구조체 필드와 함수 시그니처를 변경하지 마시오.
//! - unsafe를 사용하지 마시오.

use std::cell::Cell;
use std::future::Future;
use std::marker::PhantomPinned;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct PinnedCountdown {
    remaining: Cell<u32>,
    _pin: PhantomPinned,
}

impl PinnedCountdown {
    pub fn new(start: u32) -> Self {
        todo!()
    }
}

impl Future for PinnedCountdown {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        todo!()
    }
}
