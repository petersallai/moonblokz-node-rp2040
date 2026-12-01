//! Painted-stack measurement (Story 12.1 AC8), shared by the node's
//! `stack-report` feature and the Story 12.3 bench: paint a stack's unused
//! part, later find the lowest overwritten word.

pub const PAINT: u32 = 0xA5A5_A5A5;
/// The MPU guard covers 32 bytes at the bottom of each stack (rounded up to a
/// 32-byte boundary); stay clear of it.
pub const GUARD: usize = 64;

unsafe extern "C" {
    // cortex-m-rt: Core 0's stack runs from `_stack_start` down to `_stack_end`.
    static _stack_start: u32;
    static _stack_end: u32;
}

pub fn core0_range() -> (usize, usize) {
    let bottom = core::ptr::addr_of!(_stack_end) as usize + GUARD;
    let top = core::ptr::addr_of!(_stack_start) as usize;
    (bottom, top)
}

/// Paints Core 0's free stack below the current frame.
pub fn paint_core0() {
    let (bottom, _) = core0_range();
    let below_sp = (cortex_m::register::msp::read() as usize - 256) & !3;
    fill(bottom, below_sp);
}

pub fn fill(from: usize, to: usize) {
    let mut word = from as *mut u32;
    while (word as usize) < to {
        // SAFETY: the range lies in a stack's unused part (below the live
        // frame, or Core 1's stack before it starts), word-aligned.
        unsafe {
            word.write_volatile(PAINT);
            word = word.add(1);
        }
    }
}

/// Bytes from the lowest overwritten word to the top of the range.
pub fn used((bottom, top): (usize, usize)) -> usize {
    let mut word = bottom as *const u32;
    // SAFETY: reads inside the stack range, word-aligned.
    while (word as usize) < top && unsafe { word.read_volatile() } == PAINT {
        word = unsafe { word.add(1) };
    }
    top - word as usize
}
