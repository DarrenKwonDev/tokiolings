//! Exercise 091 - Context와 Waker
//!
//! 학습 목표
//! Waker를 저장하고 fire() 시 저장된 Waker를 깨우는 Signal/SignalFuture를 safe Rust로 구현한다.
//!
//! 요구사항
//! 1. Signal::new는 fired=0, waker=None인 상태를 만드시오.
//! 2. future()는 같은 상태를 공유하는 SignalFuture를 반환하시오.
//! 3. fire()는 fired를 1 증가시키고 저장된 Waker가 있으면 꺼내 wake()를 호출하시오.
//! 4. SignalFuture::poll은 fired > 0이면 Poll::Ready(fired), 아니면 cx.waker().clone()을 저장하고 Poll::Pending을 반환하시오.
//!
//! 제약 조건
//! - 공개 타입/메서드 시그니처를 변경하지 마시오.
//! - unsafe를 사용하지 마시오.

use std::future::Future;
use std::pin::Pin;
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Waker};

#[derive(Default)]
struct SignalState {
    fired: u32,
    waker: Option<Waker>,
}

#[derive(Clone)]
pub struct Signal {
    state: Arc<Mutex<SignalState>>,
}

pub struct SignalFuture {
    state: Arc<Mutex<SignalState>>,
}

impl Signal {
    pub fn new() -> Self {
        Self {
            state: Arc::new(Mutex::new(SignalState::default())),
        }
    }

    pub fn future(&self) -> SignalFuture {
        todo!()
    }

    pub fn fire(&self) {
        todo!()
    }
}

impl Future for SignalFuture {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        todo!()
    }
}
