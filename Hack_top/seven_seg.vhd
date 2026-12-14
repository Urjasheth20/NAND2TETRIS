library IEEE;
use IEEE.STD_LOGIC_1164.ALL;
use IEEE.NUMERIC_STD.ALL;

entity Seven_Segment_Display is
    Port (
        CLK   : in  STD_LOGIC;
        VALUE : in  STD_LOGIC_VECTOR(15 downto 0);
        AN    : out STD_LOGIC_VECTOR(7 downto 0);
        SEG   : out STD_LOGIC_VECTOR(6 downto 0);
        DP    : out STD_LOGIC
    );
end Seven_Segment_Display;

architecture Behavioral of Seven_Segment_Display is

    signal bcd : STD_LOGIC_VECTOR(19 downto 0);

    -- Digit changes every 2^15 clocks:
    --   25 MHz -> 1.31 ms per digit, about 95 Hz for a full scan.
    -- If CLK changes, keep the digit period near 1.3 ms:
    --   50 MHz  -> use bits (18 downto 16) and a 19-bit counter
    --   100 MHz -> use bits (19 downto 17) and a 20-bit counter
    signal refresh_count : unsigned(17 downto 0) := (others => '0');

begin

    -- 16-bit binary to 5-digit BCD converter
    process(VALUE)
        variable temp : unsigned(19 downto 0);
    begin
        temp := (others => '0');

        for i in 15 downto 0 loop

            for j in 0 to 4 loop
                if temp(j*4+3 downto j*4) > 4 then
                    temp(j*4+3 downto j*4) :=
                        temp(j*4+3 downto j*4) + 3;
                end if;
            end loop;

            temp := shift_left(temp, 1);
            temp(0) := VALUE(i);

        end loop;

        bcd <= STD_LOGIC_VECTOR(temp);
    end process;

    -- Display refresh counter
    process(CLK)
    begin
        if rising_edge(CLK) then
            refresh_count <= refresh_count + 1;
        end if;
    end process;

    -- Five-digit multiplexing
    process(refresh_count, bcd)
        variable digit_value : STD_LOGIC_VECTOR(3 downto 0);
    begin

        AN <= (others => '1');
        SEG <= "1111111";
        DP <= '1';
        digit_value := "0000";

        case refresh_count(17 downto 15) is

            when "000" =>
                digit_value := bcd(3 downto 0);
                AN(0) <= '0';

            when "001" =>
                digit_value := bcd(7 downto 4);
                AN(1) <= '0';

            when "010" =>
                digit_value := bcd(11 downto 8);
                AN(2) <= '0';

            when "011" =>
                digit_value := bcd(15 downto 12);
                AN(3) <= '0';

            when "100" =>
                digit_value := bcd(19 downto 16);
                AN(4) <= '0';

            when others =>
                digit_value := "0000";

        end case;

        case digit_value is

            when "0000" => SEG <= "1000000";
            when "0001" => SEG <= "1111001";
            when "0010" => SEG <= "0100100";
            when "0011" => SEG <= "0110000";
            when "0100" => SEG <= "0011001";
            when "0101" => SEG <= "0010010";
            when "0110" => SEG <= "0000010";
            when "0111" => SEG <= "1111000";
            when "1000" => SEG <= "0000000";
            when "1001" => SEG <= "0010000";
            when others => SEG <= "1111111";

        end case;

    end process;

end Behavioral;