// Reference solution for Exercise 091 - Context와 Waker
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
        SignalFuture {
            state: Arc::clone(&self.state),
        }
    }

    pub fn fire(&self) {
        let waker = {
            let mut state = self.state.lock().expect("signal state poisoned");
            state.fired += 1;
            state.waker.take()
        };
        // Wake outside the lock to avoid holding it during arbitrary waker code.
        if let Some(waker) = waker {
            waker.wake();
        }
    }
}

impl Future for SignalFuture {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        let mut state = self.state.lock().expect("signal state poisoned");
        if state.fired > 0 {
            Poll::Ready(state.fired)
        } else {
            state.waker = Some(cx.waker().clone());
            Poll::Pending
        }
    }
}
