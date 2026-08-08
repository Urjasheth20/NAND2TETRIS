library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity hack_alu_tb is
end entity hack_alu_tb;

architecture structural of hack_alu_tb is

    signal X_tb       : STD_LOGIC_VECTOR(15 downto 0);
    signal Y_tb       : STD_LOGIC_VECTOR(15 downto 0);

    signal ZX_tb      : STD_LOGIC;
    signal NX_tb      : STD_LOGIC;
    signal ZY_tb      : STD_LOGIC;
    signal NY_tb      : STD_LOGIC;
    signal F_tb       : STD_LOGIC;
    signal NO_tb      : STD_LOGIC;

    signal OUT_ALU_tb : STD_LOGIC_VECTOR(15 downto 0);
    signal ZR_tb      : STD_LOGIC;
    signal NG_tb      : STD_LOGIC;

begin

    DUT : entity work.Hack_ALU
        port map (
            X       => X_tb,
            Y       => Y_tb,
            ZX      => ZX_tb,
            NX      => NX_tb,
            ZY      => ZY_tb,
            NY      => NY_tb,
            F       => F_tb,
            NO      => NO_tb,
            OUT_ALU => OUT_ALU_tb,
            ZR      => ZR_tb,
            NG      => NG_tb
        );

    
  stimulus : process
begin

    -- 0
    X_tb  <= "0000000000000010";
    Y_tb  <= "0000000000000011";
    ZX_tb <= '1';
    NX_tb <= '0';
    ZY_tb <= '1';
    NY_tb <= '0';
    F_tb  <= '1';
    NO_tb <= '0';
    wait for 10 ns;

    -- 1
    X_tb  <= "0000000000000010";
    Y_tb  <= "0000000000000011";
    ZX_tb <= '1';
    NX_tb <= '1';
    ZY_tb <= '1';
    NY_tb <= '1';
    F_tb  <= '1';
    NO_tb <= '1';
    wait for 10 ns;

    -- X = 2
    X_tb  <= "0000000000000010";
    Y_tb  <= "0000000000000011";
    ZX_tb <= '0';
    NX_tb <= '0';
    ZY_tb <= '1';
    NY_tb <= '1';
    F_tb  <= '0';
    NO_tb <= '0';
    wait for 10 ns;

    -- Y = 3
    X_tb  <= "0000000000000010";
    Y_tb  <= "0000000000000011";
    ZX_tb <= '1';
    NX_tb <= '1';
    ZY_tb <= '0';
    NY_tb <= '0';
    F_tb  <= '0';
    NO_tb <= '0';
    wait for 10 ns;

    -- X + Y = 2 + 3 = 5
    X_tb  <= "0000000000000010";
    Y_tb  <= "0000000000000011";
    ZX_tb <= '0';
    NX_tb <= '0';
    ZY_tb <= '0';
    NY_tb <= '0';
    F_tb  <= '1';
    NO_tb <= '0';
    wait for 10 ns;

    -- X AND Y = 2 AND 3 = 2
    X_tb  <= "0000000000000010";
    Y_tb  <= "0000000000000011";
    ZX_tb <= '0';
    NX_tb <= '0';
    ZY_tb <= '0';
    NY_tb <= '0';
    F_tb  <= '0';
    NO_tb <= '0';
    wait for 10 ns;

    -- X + 1 = 4 + 1 = 5
    X_tb  <= "0000000000000100";
    Y_tb  <= "0000000000000000";
    ZX_tb <= '0';
    NX_tb <= '1';
    ZY_tb <= '1';
    NY_tb <= '1';
    F_tb  <= '1';
    NO_tb <= '1';
    wait for 10 ns;

    -- X - 1 = 5 - 1 = 4
    X_tb  <= "0000000000000101";
    Y_tb  <= "0000000000000000";
    ZX_tb <= '0';
    NX_tb <= '0';
    ZY_tb <= '1';
    NY_tb <= '1';
    F_tb  <= '1';
    NO_tb <= '0';
    wait for 10 ns;

    -- X - Y = 7 - 3 = 4
    X_tb  <= "0000000000000111";
    Y_tb  <= "0000000000000011";
    ZX_tb <= '0';
    NX_tb <= '1';
    ZY_tb <= '0';
    NY_tb <= '0';
    F_tb  <= '1';
    NO_tb <= '1';
    wait for 10 ns;

    -- Y - X = 8 - 2 = 6
    X_tb  <= "0000000000000010";
    Y_tb  <= "0000000000001000";
    ZX_tb <= '0';
    NX_tb <= '0';
    ZY_tb <= '0';
    NY_tb <= '1';
    F_tb  <= '1';
    NO_tb <= '1';
    wait for 10 ns;

    -- Zero flag test: X = 0
    X_tb  <= "0000000000000000";
    Y_tb  <= "0000000000000001";
    ZX_tb <= '0';
    NX_tb <= '0';
    ZY_tb <= '1';
    NY_tb <= '1';
    F_tb  <= '0';
    NO_tb <= '0';
    wait for 10 ns;

    wait;

    end process;

end architecture structural;