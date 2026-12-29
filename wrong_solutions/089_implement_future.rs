// Representative WRONG solution for Exercise 089 - Future trait 직접 구현
// This file exists only for grader verification; it must fail the tests.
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

    fn poll(self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<T> {
        // Wrong: never resolves.
        Poll::Pending
    }
}
