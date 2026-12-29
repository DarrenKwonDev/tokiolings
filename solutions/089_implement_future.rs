// Reference solution for Exercise 089 - Future trait 직접 구현
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct ReadyOnce<T> {
    value: Option<T>,
}

impl<T> ReadyOnce<T> {
    pub fn new(value: T) -> Self {
        Self { value: Some(value) }
    }
}

impl<T: Unpin> Future for ReadyOnce<T> {
    type Output = T;

    fn poll(mut self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<T> {
        match self.value.take() {
            Some(value) => Poll::Ready(value),
            None => panic!("ReadyOnce polled after completion"),
        }
    }
}
