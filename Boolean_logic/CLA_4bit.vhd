library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity CLA_4bit is
    port (
        A       : in  STD_LOGIC_VECTOR(3 downto 0);
        B       : in  STD_LOGIC_VECTOR(3 downto 0);
        CIN     : in  STD_LOGIC;
        SUM     : out STD_LOGIC_VECTOR(3 downto 0);
        P_GROUP : out STD_LOGIC;
        G_GROUP : out STD_LOGIC
    );
end entity CLA_4bit;

architecture Structural of CLA_4bit is

    signal P : STD_LOGIC_VECTOR(3 downto 0);
    signal G : STD_LOGIC_VECTOR(3 downto 0);
    signal C : STD_LOGIC_VECTOR(3 downto 0);

    signal P10, P21, P32 : STD_LOGIC;
    signal P210, P321 : STD_LOGIC;

    signal T10 : STD_LOGIC;
    signal T20, T21, O20 : STD_LOGIC;
    signal T30, T31, T32 : STD_LOGIC;
    signal O30, O31 : STD_LOGIC;

    signal TG0, TG1, TG2 : STD_LOGIC;
    signal OG0, OG1 : STD_LOGIC;

begin

    C(0) <= CIN;

    GEN_BITS : for i in 0 to 3 generate

        XOR_P : entity work.ExorGate
            port map (
                A        => A(i),
                B        => B(i),
                out_Exor => P(i)
            );

        AND_G : entity work.AndGate
            port map (
                A       => A(i),
                B       => B(i),
                out_AND => G(i)
            );

    end generate;

    AND_P10 : entity work.AndGate
        port map (
            A       => P(1),
            B       => P(0),
            out_AND => P10
        );

    AND_P21 : entity work.AndGate
        port map (
            A       => P(2),
            B       => P(1),
            out_AND => P21
        );

    AND_P32 : entity work.AndGate
        port map (
            A       => P(3),
            B       => P(2),
            out_AND => P32
        );

    AND_P210 : entity work.AndGate
        port map (
            A       => P21,
            B       => P(0),
            out_AND => P210
        );

    AND_P321 : entity work.AndGate
        port map (
            A       => P32,
            B       => P(1),
            out_AND => P321
        );

    AND_C10 : entity work.AndGate
        port map (
            A       => P(0),
            B       => C(0),
            out_AND => T10
        );

    OR_C1 : entity work.OrGate
        port map (
            A      => G(0),
            B      => T10,
            out_OR => C(1)
        );

    AND_C20 : entity work.AndGate
        port map (
            A       => P(1),
            B       => G(0),
            out_AND => T20
        );

    AND_C21 : entity work.AndGate
        port map (
            A       => P10,
            B       => C(0),
            out_AND => T21
        );

    OR_C20 : entity work.OrGate
        port map (
            A      => G(1),
            B      => T20,
            out_OR => O20
        );

    OR_C21 : entity work.OrGate
        port map (
            A      => O20,
            B      => T21,
            out_OR => C(2)
        );

    AND_C30 : entity work.AndGate
        port map (
            A       => P(2),
            B       => G(1),
            out_AND => T30
        );

    AND_C31 : entity work.AndGate
        port map (
            A       => P21,
            B       => G(0),
            out_AND => T31
        );

    AND_C32 : entity work.AndGate
        port map (
            A       => P210,
            B       => C(0),
            out_AND => T32
        );

    OR_C30 : entity work.OrGate
        port map (
            A      => G(2),
            B      => T30,
            out_OR => O30
        );

    OR_C31 : entity work.OrGate
        port map (
            A      => T31,
            B      => T32,
            out_OR => O31
        );

    OR_C32 : entity work.OrGate
        port map (
            A      => O30,
            B      => O31,
            out_OR => C(3)
        );

    GEN_SUM : for i in 0 to 3 generate

        XOR_SUM : entity work.ExorGate
            port map (
                A        => P(i),
                B        => C(i),
                out_Exor => SUM(i)
            );

    end generate;

    AND_PGROUP : entity work.AndGate
        port map (
            A       => P32,
            B       => P10,
            out_AND => P_GROUP
        );

    AND_GG0 : entity work.AndGate
        port map (
            A       => P(3),
            B       => G(2),
            out_AND => TG0
        );

    AND_GG1 : entity work.AndGate
        port map (
            A       => P32,
            B       => G(1),
            out_AND => TG1
        );

    AND_GG2 : entity work.AndGate
        port map (
            A       => P321,
            B       => G(0),
            out_AND => TG2
        );

    OR_GG0 : entity work.OrGate
        port map (
            A      => G(3),
            B      => TG0,
            out_OR => OG0
        );

    OR_GG1 : entity work.OrGate
        port map (
            A      => TG1,
            B      => TG2,
            out_OR => OG1
        );

    OR_GG2 : entity work.OrGate
        port map (
            A      => OG0,
            B      => OG1,
            out_OR => G_GROUP
        );

end architecture Structural;