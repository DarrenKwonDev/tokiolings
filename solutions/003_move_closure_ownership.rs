// Reference solution for Exercise 003 - move closure와 소유권 이전
use std::thread::{self, ThreadId};

pub fn move_string_into_thread(text: String) -> (String, ThreadId) {
    let handle = thread::spawn(move || (text, thread::current().id()));
    handle.join().expect("worker thread panicked")
}
