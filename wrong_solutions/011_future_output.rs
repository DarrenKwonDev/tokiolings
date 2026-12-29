// Representative WRONG solution for Exercise 011 - Future의 Output
// This file exists only for grader verification; it must fail the tests.
async fn number() -> i32 {
    40 + 2
}

async fn label() -> &'static str {
    "tokio"
}

async fn flag() -> bool {
    true
}

pub async fn collect_outputs() -> (i32, &'static str, bool) {
    // Wrong: hard-coded values instead of awaiting the futures.
    (0, "tokio", false)
}
