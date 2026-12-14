library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

library UNISIM;
use UNISIM.VComponents.all;

entity D_FF is
    Port (
        D    : in  STD_LOGIC;
        CLK  : in  STD_LOGIC;
        Q    : out STD_LOGIC;
        Qbar : out STD_LOGIC
    );
end D_FF;

architecture Structural of D_FF is

    signal q_int : STD_LOGIC;

begin

    FF1 : FDRE
        generic map (
            INIT => '0'
        )
        port map (
            Q  => q_int,
            C  => CLK,
            CE => '1',
            R  => '0',
            D  => D
        );

    Q    <= q_int;
    Qbar <= not q_int;

end Structural;