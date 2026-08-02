library IEEE;
use IEEE.STD_LOGIC_1164.ALL;
use IEEE.NUMERIC_STD.ALL;

entity bram_16k_x16 is
    Port ( 
        CLK  : in  std_logic;                       
        WE   : in  std_logic;                       
        addr : in  std_logic_vector(13 downto 0);   -- 14 bits for 16K depth
        din  : in  std_logic_vector(15 downto 0);   -- 16-bit data input
        dout : out std_logic_vector(15 downto 0)    -- 16-bit data output
    );
end bram_16k_x16;

architecture rtl of bram_16k_x16 is

   
    type ram_type is array (0 to 16383) of std_logic_vector(15 downto 0);
    signal ram : ram_type;

begin

    process(CLK)
    begin
        if rising_edge(CLK) then
            
            if WE = '1' then
                ram(to_integer(unsigned(addr))) <= din;
            end if;
            
            
            dout <= ram(to_integer(unsigned(addr)));
        end if;
    end process;

end rtl;