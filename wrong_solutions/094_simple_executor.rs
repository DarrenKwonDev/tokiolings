// Representative WRONG solution for Exercise 094 - 간단한 Executor
// This file exists only for grader verification; it must fail the tests.
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll, Waker};

pub fn block_on_simple<F: Future>(future: F) -> F::Output {
    // Wrong: polls only once with a no-op waker and gives up on Pending.
    let mut cx = Context::from_waker(Waker::noop());
    let mut future = Box::pin(future);
    match future.as_mut().poll(&mut cx) {
        Poll::Ready(value) => value,
        Poll::Pending => panic!("future was pending; executor gave up"),
    }
}
