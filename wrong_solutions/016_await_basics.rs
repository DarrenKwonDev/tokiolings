// Representative WRONG solution for Exercise 016 - await 기본 사용
// This file exists only for grader verification; it must fail the tests.
async fn value(n: i32) -> i32 {
    n * 2
}

pub async fn sequential_values() -> Vec<i32> {
    // Wrong: the last element does not match value(3).
    vec![2, 4, 8]
}
