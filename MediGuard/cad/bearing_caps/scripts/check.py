"""Fit and clamp-stack checks. Run: SEG=48 python check.py"""
from build import *

def ov(a, b):
    i = a ^ b
    return 0.0 if i.is_empty() else i.volume()

A, B, L, brg = cap_A(), cap_B(), LH.l_hinge(), bearing()
print(f"stack along the axis (y): cap B head {Y_HEAD_B[1]:.1f}..{Y_HEAD_B[0]:.1f} | board {BOARD_T:.1f} mm | L leg {T_LEG:.1f}..0 | boss 0..{-BOSS_H:.1f} | "
      f"bearing {Y_BRG0:.1f}..{Y_BRG1:.1f} | pin end {Y_PIN_END:.1f} | cap {Y_CUP_RIM:.1f}..{Y_CUP_END:.1f}")
print("overlaps (all should be 0): A-B", round(ov(A, B), 3), " caps-L", round(ov(A + B, L), 3),
      " caps-bearing", round(ov(A + B, brg), 3), " L-bearing", round(ov(L, brg), 3))
print("clamp contacts (> 0 = touching when pushed 0.05 together):")
print(f"   cap B head to L leg       : {Y_HEAD_B[0] - T_LEG:.2f} mm for the board (board {BOARD_T:.1f} mm, L hinge + board = {STACK_T:.0f} mm)")
print("   L boss on inner ring      :", round(ov(L.translate([0, -0.05, 0]), brg), 2), "mm3")
print("   cap rim on inner ring     :", round(ov(A.translate([0, 0.05, 0]), brg), 2), "mm3")
print(f"   pin end to cup floor      : {Y_PIN_END - Y_CUP_FLOOR:.2f} mm gap (the rim seats on the inner ring, not on the pin end)")
print(f"inner ring only: cap ring r {CUP_OD/2:.2f}, boss r {LH.BOSS_D/2:.2f} < inner ring r {BRG_IN_RACE/2:.1f}")
print(f"cap brim: {COVER_D:.0f} mm across over the {BRG_OD:.0f} mm bearing, {STANDOFF:.1f} mm off its face "
      f"(brim pushed {STANDOFF - 0.05:.2f} toward the bearing still clear: {round(ov((A - cyl_y(CUP_OD/2 + 0.01, -30, 0)).translate([0, STANDOFF - 0.05, 0]), brg), 3)} mm3)")
print(f"cap over the pin: {PIN_OUT:.1f} mm of grip, modelled {CUP_ID - PIN_D:+.2f} mm on diameter "
      f"(about {CUP_ID - 0.15 - PIN_D:+.2f} once printed: a light press), cap wall {(CUP_OD - CUP_ID)/2:.2f} mm")
print(f"yellow overall {Y_HEAD_B[1] - Y_TIP_B:.1f} mm, pin under the head {Y_HEAD_B[0] - Y_TIP_B:.1f} mm; "
      f"tip is {Y_BRG1 - Y_TIP_B:+.1f} mm past the bearing's free face (with L hinge + board = {STACK_T:.0f} mm)")
