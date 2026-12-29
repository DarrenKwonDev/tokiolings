// Representative WRONG solution for Exercise 095 - Task Queue 및 Wake-up 실험
// This file exists only for grader verification; it must fail the tests.
use std::collections::VecDeque;
use std::future::Future;
use std::pin::Pin;
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};

struct NoopWaker;

impl Wake for NoopWaker {
    fn wake(self: Arc<Self>) {}
    fn wake_by_ref(self: &Arc<Self>) {}
}

pub fn run_tasks(futures: Vec<Pin<Box<dyn Future<Output = u32>>>>) -> Vec<u32> {
    // Wrong: ignores wakers and busy-requeues every Pending task. It produces the
    // right results but polls tasks that are not ready far too often.
    let waker = Waker::from(Arc::new(NoopWaker));
    let mut cx = Context::from_waker(&waker);
    let task_count = futures.len();
    let mut tasks: Vec<Option<Pin<Box<dyn Future<Output = u32>>>>> =
        futures.into_iter().map(Some).collect();
    let mut results: Vec<Option<u32>> = (0..task_count).map(|_| None).collect();
    let mut queue: VecDeque<usize> = (0..task_count).collect();

    while let Some(id) = queue.pop_front() {
        let mut future = tasks[id].take().expect("task slot empty");
        match future.as_mut().poll(&mut cx) {
            Poll::Ready(value) => {
                results[id] = Some(value);
            }
            Poll::Pending => {
                tasks[id] = Some(future);
                queue.push_back(id); // busy polling
            }
        }
    }

    results.into_iter().map(|result| result.unwrap()).collect()
}
