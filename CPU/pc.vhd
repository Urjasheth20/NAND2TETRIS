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

    S1_OR : entity work.OrGate
        port map (
            IN1  => RESET,
            IN2  => LOAD,
            OUT1 => SEL(1)
        );

    LOAD_NOT : entity work.NotGate
        port map (
            IN1  => LOAD,
            OUT1 => LOAD_BAR
        );

    INC_AND : entity work.AndGate
        port map (
            IN1  => INC,
            IN2  => LOAD_BAR,
            OUT1 => INC_LOAD
        );

    S0_OR : entity work.OrGate
        port map (
            IN1  => RESET,
            IN2  => INC_LOAD,
            OUT1 => SEL(0)
        );

    INC_16 : entity work.Inc16
        port map (
            IN1  => PC_OUT,
            OUT1 => PC_INC
        );

    PC_MUX : entity work.MUX_4X1
        port map (
            I0      => PC_OUT,
            I1      => PC_INC,
            I2      => IN_PC,
            I3      => (others => '0'),
            SEL     => SEL,
            OUT_MUX => MUX_OUT
        );

    PC_REG : entity work.bit_16_reg
        port map (
            D_IN  => MUX_OUT,
            LOAD  => '1',
            CLK   => CLK,
            D_OUT => PC_OUT
        );

    OUT_PC <= PC_OUT;

end architecture Structural;