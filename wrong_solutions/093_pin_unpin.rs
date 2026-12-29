// Representative WRONG solution for Exercise 093 - Pin과 Unpin 기초
// This file exists only for grader verification; it must fail the tests.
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
        Self {
            remaining: Cell::new(start),
            _pin: PhantomPinned,
        }
    }
}

impl Future for PinnedCountdown {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<u32> {
        // Wrong: reports the initial value immediately instead of counting down.
        Poll::Ready(self.remaining.get())
    }
}
