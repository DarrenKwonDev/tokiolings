// Reference solution for Exercise 093 - Pin과 Unpin 기초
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

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<u32> {
        // Pin<&mut Self> derefs to &Self; Cell lets us mutate through a shared reference.
        let remaining = self.remaining.get();
        if remaining == 0 {
            Poll::Ready(0)
        } else {
            self.remaining.set(remaining - 1);
            cx.waker().wake_by_ref();
            Poll::Pending
        }
    }
}
