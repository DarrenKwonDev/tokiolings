// Reference solution for Exercise 092 - Custom Future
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

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<T> {
        if !self.yielded {
            self.yielded = true;
            cx.waker().wake_by_ref();
            Poll::Pending
        } else {
            match self.value.take() {
                Some(value) => Poll::Ready(value),
                None => panic!("YieldThenValue polled after completion"),
            }
        }
    }
}
