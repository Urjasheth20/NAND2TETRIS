import cocotb
from cocotb.triggers import Timer

async def drive_alu(dut, x_val, y_val, zx, nx, zy, ny, f, no):
    """Helper function to drive inputs into the VHDL Hack ALU."""
    dut.X.value = x_val
    dut.Y.value = y_val
    dut.ZX.value = zx
    dut.NX.value = nx
    dut.ZY.value = zy
    dut.NY.value = ny
    dut.F.value = f
    dut.NO.value = no
    
    await Timer(1, unit="ns")

@cocotb.test()
async def test_hack_alu_operations(dut):
    """Test basic operations on the VHDL Hack ALU."""
    
    # Test Addition (x + y)
    await drive_alu(dut, x_val=15, y_val=25, zx=0, nx=0, zy=0, ny=0, f=1, no=0)
    
    assert dut.OUT_ALU.value == 40, f"Addition Failed: expected 40, got {dut.OUT.value}"
    assert dut.ZR.value == 0, "Zero flag should be 0"
    assert dut.NG.value == 0, "Negative flag should be 0"
    dut._log.info("VHDL Addition operation passed successfully!")