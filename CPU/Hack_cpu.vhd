---------------------------------------------------------------------------------- 
-- Company:  
-- Engineer:  
--  
-- Create Date: 02.08.2026 21:13:38 
-- Design Name:  
-- Module Name: Hack_cpu - Behavioral 
-- Project Name:  
-- Target Devices:  
-- Tool Versions:  
-- Description:  
--  
---------------------------------------------------------------------------------- 
 
library IEEE; 
use IEEE.STD_LOGIC_1164.ALL; 
 
entity Hack_cpu is 
    Port (
        INSTRUCTION : in  STD_LOGIC_VECTOR (15 downto 0); 
        INM         : in  STD_LOGIC_VECTOR (15 downto 0); 
        RESET       : in  STD_LOGIC; 
        OUTM        : out STD_LOGIC_VECTOR (15 downto 0); 
        WRITEM      : out STD_LOGIC;
        ADRM        : out STD_LOGIC_VECTOR (15 downto 0); 
        PCM         : out STD_LOGIC_VECTOR (15 downto 0); 
        CLK         : in STD_LOGIC;

        -- =====================================================
        -- DEBUG OUTPUTS
        -- =====================================================
        DEBUG_D_REG  : out STD_LOGIC_VECTOR(15 downto 0);
        DEBUG_ALU    : out STD_LOGIC_VECTOR(15 downto 0);
        DEBUG_LOAD_D : out STD_LOGIC;
        DEBUG_ALU_Y  : out STD_LOGIC_VECTOR(15 downto 0)

    ); 
end Hack_cpu; 
 
architecture Structural of Hack_cpu is 
 
component MUX16  
port( 
    I0      : in  STD_LOGIC_VECTOR(15 downto 0); 
    I1      : in  STD_LOGIC_VECTOR(15 downto 0); 
    SEL     : in  STD_LOGIC; 
    OUT_MUX : out STD_LOGIC_VECTOR(15 downto 0)
); 
end component; 
 
component bit_16_reg 
port( 
    D_IN  : in  STD_LOGIC_VECTOR(15 downto 0); 
    LOAD  : in  STD_LOGIC; 
    CLK   : in  STD_LOGIC; 
    D_OUT : out STD_LOGIC_VECTOR(15 downto 0)
); 
end component; 
 
component Hack_ALU  
port( 
    X       : in  STD_LOGIC_VECTOR(15 downto 0); 
    Y       : in  STD_LOGIC_VECTOR(15 downto 0); 
    ZX      : in  STD_LOGIC; 
    NX      : in  STD_LOGIC; 
    ZY      : in  STD_LOGIC; 
    NY      : in  STD_LOGIC; 
    F       : in  STD_LOGIC; 
    NO      : in  STD_LOGIC; 
    OUT_ALU : out STD_LOGIC_VECTOR(15 downto 0); 
    ZR      : out STD_LOGIC; 
    NG      : out STD_LOGIC
); 
end component; 
 
component PC 
port ( 
    IN_PC  : in  STD_LOGIC_VECTOR(15 downto 0);
    LOAD   : in  STD_LOGIC;
    INC    : in  STD_LOGIC;
    RESET  : in  STD_LOGIC;
    CLK    : in  STD_LOGIC;
    OUT_PC : out STD_LOGIC_VECTOR(15 downto 0)
); 
end component; 
         
component NotGate 
Port(
    A       : in STD_LOGIC; 
    OUT_NOT : out STD_LOGIC
); 
end component; 

component OrGate 
Port( 
    A      : in STD_LOGIC; 
    B      : in STD_LOGIC; 
    OUT_OR : out STD_LOGIC
); 
end component; 
     
component AndGate 
Port( 
    A       : in STD_LOGIC; 
    B       : in STD_LOGIC; 
    OUT_AND : out STD_LOGIC
); 
end component; 
     
     
signal A_REG_IN   : STD_LOGIC_VECTOR(15 downto 0); 
signal A_REG_OUT  : STD_LOGIC_VECTOR(15 downto 0); 
 
signal D_REG_OUT  : STD_LOGIC_VECTOR(15 downto 0); 
 
signal ALU_OUT    : STD_LOGIC_VECTOR(15 downto 0); 
 
signal ALU_Y      : STD_LOGIC_VECTOR(15 downto 0); 
 
signal ZR         : STD_LOGIC; 
signal NG         : STD_LOGIC; 
 
signal NOT_ZR     : STD_LOGIC; 
signal NOT_NG     : STD_LOGIC; 
 
signal LOAD_A     : STD_LOGIC; 
signal LOAD_D     : STD_LOGIC; 
signal LOAD_PC    : STD_LOGIC; 
signal INC_PC     : STD_LOGIC; 
 
signal SEL_A      : STD_LOGIC; 
signal SEL_ALU    : STD_LOGIC; 
signal NOT_I15    : STD_LOGIC; 
signal AND_OUT    : STD_LOGIC; 
 
signal POS         : STD_LOGIC; 
signal JUMP_POS    : STD_LOGIC; 
signal JUMP_ZERO   : STD_LOGIC; 
signal JUMP_NEG    : STD_LOGIC; 
signal TEMP_JUMP   : STD_LOGIC; 
signal JUMP_COND   : STD_LOGIC; 
         
begin 
 
    ----------------------------------------------------------------
    -- A REGISTER INPUT MUX
    ----------------------------------------------------------------

    MUX_1 : MUX16 
    port map ( 
        I0      => INSTRUCTION, 
        I1      => ALU_OUT, 
        SEL     => INSTRUCTION(15), 
        OUT_MUX => A_REG_IN 
    ); 
 
    ----------------------------------------------------------------
    -- NOT INSTRUCTION TYPE
    ----------------------------------------------------------------

    NOT1 : NotGate 
    port map(
        A       => INSTRUCTION(15), 
        OUT_NOT => NOT_I15 
    ); 
 
    ----------------------------------------------------------------
    -- LOAD A
    ----------------------------------------------------------------

    Or1 : OrGate 
    port map( 
        A       => NOT_I15, 
        B       => INSTRUCTION(5), 
        OUT_OR  => LOAD_A 
    ); 

    ----------------------------------------------------------------
    -- LOAD D
    ----------------------------------------------------------------

    And1 : AndGate 
    port map( 
        A       => INSTRUCTION(15), 
        B       => INSTRUCTION(4), 
        OUT_AND => LOAD_D 
    ); 
 
    ----------------------------------------------------------------
    -- A REGISTER
    ----------------------------------------------------------------

    A_REG : bit_16_reg 
    port map( 
        D_IN  => A_REG_IN, 
        D_OUT => A_REG_OUT, 
        CLK   => CLK, 
        LOAD  => LOAD_A     
    ); 
     
    ----------------------------------------------------------------
    -- ALU Y INPUT MUX
    ----------------------------------------------------------------
     
    MUX_2 : MUX16 
    port map ( 
        I0      => A_REG_OUT, 
        I1      => INM, 
        SEL     => INSTRUCTION(12), 
        OUT_MUX => ALU_Y  
    ); 
 
    ----------------------------------------------------------------
    -- D REGISTER
    ----------------------------------------------------------------

    D_REG : bit_16_reg 
    port map( 
        D_IN  => ALU_OUT, 
        D_OUT => D_REG_OUT, 
        CLK   => CLK, 
        LOAD  => LOAD_D     
    ); 
 
    ----------------------------------------------------------------
    -- ALU
    ----------------------------------------------------------------

    Hack_ALU1 : Hack_ALU 
    port map( 
        X       => D_REG_OUT, 
        Y       => ALU_Y, 
        ZX      => INSTRUCTION(11), 
        NX      => INSTRUCTION(10), 
        ZY      => INSTRUCTION(9), 
        NY      => INSTRUCTION(8), 
        F       => INSTRUCTION(7), 
        NO      => INSTRUCTION(6), 
        OUT_ALU => ALU_OUT, 
        ZR      => ZR, 
        NG      => NG 
    ); 
 
    ----------------------------------------------------------------
    -- ZERO / NEGATIVE FLAGS
    ----------------------------------------------------------------

    NOT2 : NotGate 
    port map( 
        A       => ZR, 
        OUT_NOT => NOT_ZR 
    ); 
 
    NOT3 : NotGate 
    port map( 
        A       => NG, 
        OUT_NOT => NOT_NG 
    ); 
 
    ----------------------------------------------------------------
    -- POSITIVE RESULT
    ----------------------------------------------------------------

    POS_GATE : AndGate 
    port map( 
        A       => NOT_ZR, 
        B       => NOT_NG, 
        OUT_AND => POS 
    ); 
 
    ----------------------------------------------------------------
    -- JGT
    ----------------------------------------------------------------

    JUMP_POS_GATE : AndGate 
    port map( 
        A       => INSTRUCTION(0), 
        B       => POS, 
        OUT_AND => JUMP_POS 
    ); 
 
    ----------------------------------------------------------------
    -- JEQ
    ----------------------------------------------------------------

    JUMP_ZERO_GATE : AndGate 
    port map( 
        A       => INSTRUCTION(1), 
        B       => ZR, 
        OUT_AND => JUMP_ZERO 
    ); 
 
    ----------------------------------------------------------------
    -- JLT
    ----------------------------------------------------------------

    JUMP_NEG_GATE : AndGate 
    port map( 
        A       => INSTRUCTION(2), 
        B       => NG, 
        OUT_AND => JUMP_NEG 
    ); 
 
    ----------------------------------------------------------------
    -- COMBINE JUMP CONDITIONS
    ----------------------------------------------------------------

    OR_JUMP1 : OrGate 
    port map( 
        A      => JUMP_POS, 
        B      => JUMP_ZERO, 
        OUT_OR => TEMP_JUMP 
    ); 
 
    OR_JUMP2 : OrGate 
    port map( 
        A      => TEMP_JUMP, 
        B      => JUMP_NEG, 
        OUT_OR => JUMP_COND 
    ); 
 
    ----------------------------------------------------------------
    -- PC LOAD
    ----------------------------------------------------------------

    PC_LOAD_GATE : AndGate 
    port map( 
        A       => INSTRUCTION(15), 
        B       => JUMP_COND, 
        OUT_AND => LOAD_PC 
    ); 
 
    ----------------------------------------------------------------
    -- PC INCREMENT
    ----------------------------------------------------------------

    INC_GATE : NotGate 
    port map( 
        A       => LOAD_PC, 
        OUT_NOT => INC_PC 
    ); 
 
    ----------------------------------------------------------------
    -- PROGRAM COUNTER
    ----------------------------------------------------------------

    PC1 : PC 
    port map( 
        IN_PC  => A_REG_OUT, 
        LOAD   => LOAD_PC, 
        INC    => INC_PC, 
        RESET  => RESET, 
        CLK    => CLK, 
        OUT_PC => PCM
    ); 

    ----------------------------------------------------------------
    -- MEMORY INTERFACE
    ----------------------------------------------------------------

    OUTM <= ALU_OUT;

    ADRM <= A_REG_OUT;

    WRITEM <= INSTRUCTION(15) AND INSTRUCTION(3);

    ----------------------------------------------------------------
    -- ============================================================
    -- DEBUG OUTPUTS
    -- ============================================================
    --
    -- These do NOT change CPU functionality.
    -- They simply expose internal signals to the testbench/waveform.
    --
    ----------------------------------------------------------------

    DEBUG_D_REG  <= D_REG_OUT;
    DEBUG_ALU    <= ALU_OUT;
    DEBUG_LOAD_D <= LOAD_D;
    DEBUG_ALU_Y  <= ALU_Y;

end Structural;