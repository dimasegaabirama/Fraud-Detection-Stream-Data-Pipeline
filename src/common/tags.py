from pyflink.common import Types
from pyflink.datastream import OutputTag

SIDE_OUTPUT = Types.ROW([Types.STRING(), Types.STRING(), Types.PICKLED_BYTE_ARRAY()])

DEAD_LETTER_TAG = OutputTag("dead_letter", SIDE_OUTPUT)
DUPLICATE_TAG = OutputTag("duplicates", SIDE_OUTPUT)
BLACKLIST_TAG = OutputTag("blacklist", SIDE_OUTPUT)
