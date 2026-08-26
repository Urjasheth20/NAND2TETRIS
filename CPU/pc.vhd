library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity PC is
    Port (
        IN_PC  : in  STD_LOGIC_VECTOR(15 downto 0);
        LOAD   : in  STD_LOGIC;
        INC    : in  STD_LOGIC;
        RESET  : in  STD_LOGIC;
        CLK    : in  STD_LOGIC;
        OUT_PC : out STD_LOGIC_VECTOR(15 downto 0)
    );
end entity PC;

architecture Structural of PC is

    signal PC_OUT   : STD_LOGIC_VECTOR(15 downto 0);
    signal PC_INC   : STD_LOGIC_VECTOR(15 downto 0);
    signal MUX_OUT  : STD_LOGIC_VECTOR(15 downto 0);

    signal SEL      : STD_LOGIC_VECTOR(1 downto 0);

    signal LOAD_BAR : STD_LOGIC;
    signal INC_LOAD : STD_LOGIC;

begin

    ----------------------------------------------------------------
    -- LOAD_BAR = NOT LOAD
    ----------------------------------------------------------------
    LOAD_NOT : entity work.NotGate
        port map (
            A       => LOAD,
            OUT_NOT => LOAD_BAR
        );

    ----------------------------------------------------------------
    -- INC_LOAD = INC AND NOT(LOAD)
    --
    -- Increment is allowed only when LOAD = 0.
    ----------------------------------------------------------------
    INC_AND : entity work.AndGate
        port map (
            A       => INC,
            B       => LOAD_BAR,
            OUT_AND => INC_LOAD
        );

    ----------------------------------------------------------------
    -- MUX select:
    --
    -- RESET = 1       -> SEL = 11 -> I3 = 0
    -- LOAD  = 1       -> SEL = 10 -> I2 = IN_PC
    -- INC   = 1       -> SEL = 01 -> I1 = PC + 1
    -- otherwise       -> SEL = 00 -> I0 = PC
    ----------------------------------------------------------------

    SEL(1) <= RESET OR LOAD;
    SEL(0) <= RESET OR INC_LOAD;

    ----------------------------------------------------------------
    -- PC + 1
    ----------------------------------------------------------------
    INC_16 : entity work.Inc16
        port map (
            IN1  => PC_OUT,
            OUT1 => PC_INC
        );

    ----------------------------------------------------------------
    -- Select next PC value
    ----------------------------------------------------------------
    PC_MUX : entity work.MUX_4X1
        port map (
            I0      => PC_OUT,
            I1      => PC_INC,
            I2      => IN_PC,
            I3      => (others => '0'),
            SEL     => SEL,
            OUT_MUX => MUX_OUT
        );

    ----------------------------------------------------------------
    -- PC register
    --
    -- The MUX already decides whether PC holds, increments,
    -- loads, or resets, so the register can always load.
    ----------------------------------------------------------------
    PC_REG : entity work.bit_16_reg
        port map (
            D_IN  => MUX_OUT,
            LOAD  => '1',
            CLK   => CLK,
            D_OUT => PC_OUT
        );

    ----------------------------------------------------------------
    -- Output
    ----------------------------------------------------------------
    OUT_PC <= PC_OUT;

end architecture Structural;