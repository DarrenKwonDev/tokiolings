// Representative WRONG solution for Exercise 090 - Poll::Ready / Poll::Pending
// This file exists only for grader verification; it must fail the tests.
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
        // Wrong: reaches Ready one poll too early and does not wake when it becomes ready next.
        if self.remaining <= 1 {
            self.remaining = 0;
            Poll::Ready("liftoff")
        } else {
            self.remaining -= 1;
            cx.waker().wake_by_ref();
            Poll::Pending
        }
    }
}
