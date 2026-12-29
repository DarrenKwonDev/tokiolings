// Representative WRONG solution for Exercise 092 - Custom Future
// This file exists only for grader verification; it must fail the tests.
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct YieldThenValue<T> {
    value: Option<T>,
    yielded: bool,
}

impl<T> YieldThenValue<T> {
    pub fn new(value: T) -> Self {
        Self {
            value: Some(value),
            yielded: false,
        }
    }
}

impl<T: Unpin> Future for YieldThenValue<T> {
    type Output = T;

    fn poll(mut self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<T> {
        // Wrong: returns Pending on the first poll without waking, so an executor
        // that relies on wake-ups never polls it again.
        if !self.yielded {
            self.yielded = true;
            Poll::Pending
        } else {
            Poll::Ready(self.value.take().unwrap())
        }
    }
}
