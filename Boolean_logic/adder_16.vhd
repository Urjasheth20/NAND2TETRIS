
library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity adder_16 is
    port (
        A    : in  STD_LOGIC_VECTOR(15 downto 0);
        B    : in  STD_LOGIC_VECTOR(15 downto 0);
        SUM  : out STD_LOGIC_VECTOR(15 downto 0);
        COUT : out STD_LOGIC
    );
end entity adder_16;

architecture Structural of adder_16 is

    signal P_BLOCK : STD_LOGIC_VECTOR(3 downto 0);
    signal G_BLOCK : STD_LOGIC_VECTOR(3 downto 0);
    signal C_BLOCK : STD_LOGIC_VECTOR(4 downto 0);

begin

    CARRY_LOOKAHEAD : entity work.CLA_Carry_Unit
        port map (
            P_GROUP => P_BLOCK,
            G_GROUP => G_BLOCK,
            C       => C_BLOCK
        );

    CLA0 : entity work.CLA_4bit
        port map (
            A       => A(3 downto 0),
            B       => B(3 downto 0),
            CIN     => C_BLOCK(0),
            SUM     => SUM(3 downto 0),
            P_GROUP => P_BLOCK(0),
            G_GROUP => G_BLOCK(0)
        );

    CLA1 : entity work.CLA_4bit
        port map (
            A       => A(7 downto 4),
            B       => B(7 downto 4),
            CIN     => C_BLOCK(1),
            SUM     => SUM(7 downto 4),
            P_GROUP => P_BLOCK(1),
            G_GROUP => G_BLOCK(1)
        );

    CLA2 : entity work.CLA_4bit
        port map (
            A       => A(11 downto 8),
            B       => B(11 downto 8),
            CIN     => C_BLOCK(2),
            SUM     => SUM(11 downto 8),
            P_GROUP => P_BLOCK(2),
            G_GROUP => G_BLOCK(2)
        );

    CLA3 : entity work.CLA_4bit
        port map (
            A       => A(15 downto 12),
            B       => B(15 downto 12),
            CIN     => C_BLOCK(3),
            SUM     => SUM(15 downto 12),
            P_GROUP => P_BLOCK(3),
            G_GROUP => G_BLOCK(3)
        );

    COUT <= C_BLOCK(4);

end architecture Structural;
