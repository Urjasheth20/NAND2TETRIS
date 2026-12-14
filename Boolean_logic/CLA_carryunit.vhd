library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity CLA_Carry_Unit is
    port (
        P_GROUP : in  STD_LOGIC_VECTOR(3 downto 0);
        G_GROUP : in  STD_LOGIC_VECTOR(3 downto 0);
        C       : out STD_LOGIC_VECTOR(4 downto 0)
    );
end entity CLA_Carry_Unit;

architecture Structural of CLA_Carry_Unit is

    signal P21, P32, P321 : STD_LOGIC;
    signal T20 : STD_LOGIC;
    signal T30, T31, O30 : STD_LOGIC;
    signal T40, T41, T42 : STD_LOGIC;
    signal O40, O41 : STD_LOGIC;

begin

    C(0) <= '0';

    C(1) <= G_GROUP(0);

    AND_P21 : entity work.AndGate
        port map (
            A       => P_GROUP(2),
            B       => P_GROUP(1),
            out_AND => P21
        );

    AND_P32 : entity work.AndGate
        port map (
            A       => P_GROUP(3),
            B       => P_GROUP(2),
            out_AND => P32
        );

    AND_P321 : entity work.AndGate
        port map (
            A       => P32,
            B       => P_GROUP(1),
            out_AND => P321
        );

    AND_C20 : entity work.AndGate
        port map (
            A       => P_GROUP(1),
            B       => G_GROUP(0),
            out_AND => T20
        );

    OR_C20 : entity work.OrGate
        port map (
            A      => G_GROUP(1),
            B      => T20,
            out_OR => C(2)
        );

    AND_C30 : entity work.AndGate
        port map (
            A       => P_GROUP(2),
            B       => G_GROUP(1),
            out_AND => T30
        );

    AND_C31 : entity work.AndGate
        port map (
            A       => P21,
            B       => G_GROUP(0),
            out_AND => T31
        );

    OR_C30 : entity work.OrGate
        port map (
            A      => G_GROUP(2),
            B      => T30,
            out_OR => O30
        );

    OR_C31 : entity work.OrGate
        port map (
            A      => O30,
            B      => T31,
            out_OR => C(3)
        );

    AND_C40 : entity work.AndGate
        port map (
            A       => P_GROUP(3),
            B       => G_GROUP(2),
            out_AND => T40
        );

    AND_C41 : entity work.AndGate
        port map (
            A       => P32,
            B       => G_GROUP(1),
            out_AND => T41
        );

    AND_C42 : entity work.AndGate
        port map (
            A       => P321,
            B       => G_GROUP(0),
            out_AND => T42
        );

    OR_C40 : entity work.OrGate
        port map (
            A      => G_GROUP(3),
            B      => T40,
            out_OR => O40
        );

    OR_C41 : entity work.OrGate
        port map (
            A      => T41,
            B      => T42,
            out_OR => O41
        );

    OR_C42 : entity work.OrGate
        port map (
            A      => O40,
            B      => O41,
            out_OR => C(4)
        );

end architecture Structural;