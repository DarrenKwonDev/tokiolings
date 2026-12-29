// Representative WRONG solution for Exercise 037 - async block의 캡처
// This file exists only for grader verification; it must fail the tests.
pub async fn append_via_block(buf: &mut Vec<i32>, value: i32) -> usize {
    // Wrong: mutates a copy, so the caller's Vec never changes.
    let mut copy = buf.clone();
    copy.push(value + 1);
    copy.len()
}
