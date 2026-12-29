// Reference solution for Exercise 095 - Task Queue 및 Wake-up 실험
use std::collections::VecDeque;
use std::future::Future;
use std::pin::Pin;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Wake, Waker};

struct Scheduler {
    queue: Mutex<VecDeque<usize>>,
    scheduled: Vec<AtomicBool>,
}

struct TaskWaker {
    id: usize,
    scheduler: Arc<Scheduler>,
}

impl TaskWaker {
    fn schedule(&self) {
        // Only enqueue once per wake-up. Spell out the shared `scheduled` flag.
        if !self.scheduler.scheduled[self.id].swap(true, Ordering::SeqCst) {
            self.scheduler
                .queue
                .lock()
                .expect("scheduler queue poisoned")
                .push_back(self.id);
        }
    }
}

impl Wake for TaskWaker {
    fn wake(self: Arc<Self>) {
        self.schedule();
    }

    fn wake_by_ref(self: &Arc<Self>) {
        self.schedule();
    }
}

pub fn run_tasks(futures: Vec<Pin<Box<dyn Future<Output = u32>>>>) -> Vec<u32> {
    let task_count = futures.len();
    let scheduler = Arc::new(Scheduler {
        queue: Mutex::new((0..task_count).collect()),
        scheduled: (0..task_count).map(|_| AtomicBool::new(true)).collect(),
    });
    let wakers: Vec<Waker> = (0..task_count)
        .map(|id| {
            Waker::from(Arc::new(TaskWaker {
                id,
                scheduler: Arc::clone(&scheduler),
            }))
        })
        .collect();

    let mut tasks: Vec<Option<Pin<Box<dyn Future<Output = u32>>>>> =
        futures.into_iter().map(Some).collect();
    let mut results: Vec<Option<u32>> = (0..task_count).map(|_| None).collect();

    loop {
        let next_id = scheduler
            .queue
            .lock()
            .expect("scheduler queue poisoned")
            .pop_front();
        let Some(id) = next_id else {
            break;
        };

        // Mark the task as not scheduled before polling, so a wake during poll
        // (or from another task) enqueues it again.
        scheduler.scheduled[id].store(false, Ordering::SeqCst);
        let mut future = tasks[id]
            .take()
            .expect("completed task was scheduled again");
        let mut cx = Context::from_waker(&wakers[id]);
        match future.as_mut().poll(&mut cx) {
            Poll::Ready(value) => {
                results[id] = Some(value);
                // `future` is dropped here; this task is never polled again.
            }
            Poll::Pending => {
                // Do NOT push the task back here. It is re-enqueued only when its
                // own waker is called later.
                tasks[id] = Some(future);
            }
        }
    }

    results
        .into_iter()
        .map(|result| result.expect("task did not complete: was its waker never called?"))
        .collect()
}
