// Representative WRONG solution for Exercise 091 - Context와 Waker
// This file exists only for grader verification; it must fail the tests.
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
        SignalFuture { state: Arc::clone(&self.state) }
    }

    pub fn fire(&self) {
        // Wrong: updates the count but never wakes the stored waker.
        let mut state = self.state.lock().unwrap();
        state.fired += 1;
    }
}

impl Future for SignalFuture {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        let mut state = self.state.lock().unwrap();
        if state.fired > 0 {
            Poll::Ready(state.fired)
        } else {
            state.waker = Some(cx.waker().clone());
            Poll::Pending
        }
    }
}
