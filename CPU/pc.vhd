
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

    signal PC_OUT  : STD_LOGIC_VECTOR(15 downto 0);
    signal PC_INC  : STD_LOGIC_VECTOR(15 downto 0);

    signal RESET_N : STD_LOGIC;
    signal LOAD_N  : STD_LOGIC;
    signal INC_N   : STD_LOGIC;

    signal HOLD_BASE : STD_LOGIC;
    signal HOLD_EN   : STD_LOGIC;
    signal INC_BASE  : STD_LOGIC;
    signal INC_EN    : STD_LOGIC;
    signal LOAD_EN   : STD_LOGIC;

    signal HOLD_16     : STD_LOGIC_VECTOR(15 downto 0);
    signal INC_MASK_16 : STD_LOGIC_VECTOR(15 downto 0);
    signal LOAD_16     : STD_LOGIC_VECTOR(15 downto 0);

    signal HOLD_DATA : STD_LOGIC_VECTOR(15 downto 0);
    signal INC_DATA  : STD_LOGIC_VECTOR(15 downto 0);
    signal LOAD_DATA : STD_LOGIC_VECTOR(15 downto 0);

    signal OR_TEMP : STD_LOGIC_VECTOR(15 downto 0);
    signal NEXT_PC : STD_LOGIC_VECTOR(15 downto 0);

begin

    RESET_INV : entity work.NotGate
        port map (
            A       => RESET,
            OUT_NOT => RESET_N
        );

    LOAD_INV : entity work.NotGate
        port map (
            A       => LOAD,
            OUT_NOT => LOAD_N
        );

    INC_INV : entity work.NotGate
        port map (
            A       => INC,
            OUT_NOT => INC_N
        );

    HOLD_CONTROL_1 : entity work.AndGate
        port map (
            A       => LOAD_N,
            B       => INC_N,
            OUT_AND => HOLD_BASE
        );

    HOLD_CONTROL_2 : entity work.AndGate
        port map (
            A       => RESET_N,
            B       => HOLD_BASE,
            OUT_AND => HOLD_EN
        );

    INC_CONTROL_1 : entity work.AndGate
        port map (
            A       => RESET_N,
            B       => LOAD_N,
            OUT_AND => INC_BASE
        );

    INC_CONTROL_2 : entity work.AndGate
        port map (
            A       => INC_BASE,
            B       => INC,
            OUT_AND => INC_EN
        );

    LOAD_CONTROL : entity work.AndGate
        port map (
            A       => RESET_N,
            B       => LOAD,
            OUT_AND => LOAD_EN
        );

    INC_16 : entity work.Inc16
        port map (
            IN1  => PC_OUT,
            OUT1 => PC_INC
        );

    HOLD_16 <= (others => HOLD_EN);
    INC_MASK_16 <= (others => INC_EN);
    LOAD_16 <= (others => LOAD_EN);

    HOLD_MASK : entity work.And16
        port map (
            A       => PC_OUT,
            B       => HOLD_16,
            OUT_AND => HOLD_DATA
        );

    INC_MASK : entity work.And16
        port map (
            A       => PC_INC,
            B       => INC_MASK_16,
            OUT_AND => INC_DATA
        );

    LOAD_MASK : entity work.And16
        port map (
            A       => IN_PC,
            B       => LOAD_16,
            OUT_AND => LOAD_DATA
        );

    OR_FIRST : entity work.Or16
        port map (
            A       => HOLD_DATA,
            B       => INC_DATA,
            OUT_OR  => OR_TEMP
        );

    OR_SECOND : entity work.Or16
        port map (
            A       => OR_TEMP,
            B       => LOAD_DATA,
            OUT_OR  => NEXT_PC
        );

    PC_REG : entity work.bit_16_reg
        port map (
            D_IN  => NEXT_PC,
            LOAD  => '1',
            CLK   => CLK,
            D_OUT => PC_OUT
        );

    OUT_PC <= PC_OUT;

end architecture Structural;
