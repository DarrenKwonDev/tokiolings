# Chapter 00. Rust Concurrency Foundations

Tokio를 배우기 전에 OS Thread 기반 동시성을 손으로 직접 다룬다. 이 챕터의 목적은 암기가 아니라 **비교 기준점**을 만드는 것이다. 스레드를 만들고 join하는 일, 데이터를 소유권째 옮기는 일, 공유 상태를 Arc와 Mutex로 감싸는 일을 직접 해 보면 이후에 Tokio의 태스크(Task)와 런타임(Runtime)이 무엇을 대신해 주고 무엇을 대신해 주지 않는지 선명해진다.

Mara Bos의 *Rust Atomics and Locks* 1장 수준을 참고하되, Atomic memory ordering 같은 심화 주제는 다루지 않는다. 여기서는 `std::thread`, `Arc`, `Mutex`, `Send`, `Sync`만 사용한다.

## 학습 목표

- std::thread::spawn과 JoinHandle로 OS Thread를 생성하고 결과를 수집한다.
- move closure로 데이터 소유권을 스레드 안으로 옮기는 이유를 이해한다.
- thread::scope가 왜 non-'static borrow를 허용하는지 설명한다.
- Arc와 Mutex로 공유 소유권과 상호 배제를 구현한다.
- Send/Sync가 타입 수준에서 무엇을 보장하는지 구분한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 001 | std::thread::spawn | Beginner | Implementation | 4분 |
| 002 | JoinHandle과 반환값 | Beginner | Implementation | 5분 |
| 003 | move closure와 소유권 이전 | Beginner | Compile Fix | 6분 |
| 004 | Scoped Threads | Beginner | Implementation | 6분 |
| 005 | Arc와 공유 소유권 | Beginner | Implementation | 6분 |
| 006 | Mutex와 MutexGuard | Beginner | Implementation | 7분 |
| 007 | Send와 Sync | Beginner | Prediction | 6분 |
| 008 | Shared Counter 종합 실습 | Intermediate | Mini Project | 12분 |

## 참고

이 챕터의 모든 함수는 동기(synchronous) 코드다. Tokio 런타임은 등장하지 않는다. 스레드 ID를 반환하는 문제는 실제로 다른 OS Thread에서 실행됐는지 확인하기 위한 장치다.

## 공식 문서

- [std::thread](https://doc.rust-lang.org/std/thread/index.html)
- [Rust Atomics and Locks - Chapter 1: Basics](https://marabos.nl/atomics/basics.html)
